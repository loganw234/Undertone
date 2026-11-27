// The C++ parse of a run's slots, behind a C ABI: parcel HOSTP, round 6 (docs/host/hostp.md).
//
// One function, ut_parse_slots. It reads `n` slots of `slot` bytes in one pass:
//   - the first slot in order whose bytes past the record are not all zero, or whose flags byte has a bit of
//     `reserved_mask` set (what host/library.py's parse_slot refuses, RECORD_SLOT or RESERVED_BITS), as *first_bad,
//     or `n` when there is none;
//   - every field of every slot copied into that field's packed column, byte for byte: column f holds n x widths[f]
//     bytes, slot i's field at i x widths[f]. Nothing is interpreted, so a column is little-endian as the slot is.
// It raises nothing and names no refusal: host/library.py's `packed` hands the slot it names to parse_slot.
//
// IT RETYPES NO FACT OF THE DEFINITION. The layout (the slot's size, the record's bytes, each field's first byte and
// width, the flags' byte and the reserved mask) is handed in by host/backend_xrt.py's SlotParse, made there from
// spec/constants.py. A layout it cannot take returns 1 with a message in `err`, which Python raises as OSError, the
// shim's convention: a width not 1, 2, 4 or 8, a field or the flags past the record, the record past the slot, no
// field, or more than 16. It uses no XRT and throws nothing, so it compiles alone.
//
// BUILD, on the box, into the shim's own library (host/xrt_shim.cpp's header has the line):
//
//     g++ -std=c++17 -O2 -Wall -shared -fPIC host/xrt_shim.cpp host/slot_parse.cpp -I"$XILINX_XRT/include" -L"$XILINX_XRT/lib" -lxrt_coreutil -o <a folder outside the tree>/libundertone_xrt.so
//
// or alone, with no XRT, for hw/e0c/routes.py's timing:
//
//     g++ -std=c++17 -O2 -Wall -shared -fPIC host/slot_parse.cpp -o <a folder outside the tree>/libundertone_parse.so
//
// The first size's test (tests/test_hostp_cxx.py) compiles this file with a driver of its own, by the PATH's g++.
//
// WHAT IT CANNOT SEE: whether `data` holds n x slot bytes and each column n x its width (the caller's; SlotParse
// makes them so); a layout that fits and is not the definition's (SlotParse makes it from the definition).

#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>

namespace {

const std::uint32_t MOST_FIELDS = 16;

}  // namespace

extern "C" {

int ut_parse_slots(const unsigned char *data, std::uint64_t n, std::uint32_t slot, std::uint32_t record_bytes,
                   std::uint32_t nfields, const std::uint32_t *offsets, const std::uint32_t *widths,
                   std::uint32_t flags_offset, std::uint32_t reserved_mask, void **columns, std::uint64_t *first_bad,
                   char *err, std::size_t errlen) {
    const bool say = err != nullptr && errlen > 0;
    if (record_bytes > slot) {
        if (say) std::snprintf(err, errlen, "ut_parse_slots: a record of %u bytes past a slot of %u", record_bytes, slot);
        return 1;
    }
    if (flags_offset >= record_bytes || reserved_mask > 255) {
        if (say)
            std::snprintf(err, errlen, "ut_parse_slots: flags at byte %u, mask %u, in a record of %u bytes", flags_offset,
                          reserved_mask, record_bytes);
        return 1;
    }
    if (nfields == 0 || nfields > MOST_FIELDS) {
        if (say) std::snprintf(err, errlen, "ut_parse_slots: %u fields; 1 to %u are taken", nfields, MOST_FIELDS);
        return 1;
    }
    unsigned char *col[MOST_FIELDS];
    std::uint32_t off[MOST_FIELDS], wid[MOST_FIELDS];
    for (std::uint32_t f = 0; f < nfields; ++f) {
        const std::uint32_t w = widths[f];
        if (!(w == 1 || w == 2 || w == 4 || w == 8) || offsets[f] > record_bytes || w > record_bytes - offsets[f]) {
            if (say) std::snprintf(err, errlen, "ut_parse_slots: field %u of %u bytes at byte %u", f, w, offsets[f]);
            return 1;
        }
        col[f] = static_cast<unsigned char *>(columns[f]);
        off[f] = offsets[f];
        wid[f] = w;
    }
    const unsigned char mask = static_cast<unsigned char>(reserved_mask);
    std::uint64_t bad = n;
    const unsigned char *s = data;
    for (std::uint64_t i = 0; i < n; ++i, s += slot) {
        unsigned char any = static_cast<unsigned char>(s[flags_offset] & mask);
        for (std::uint32_t j = record_bytes; j < slot; ++j) any = static_cast<unsigned char>(any | s[j]);
        if (any != 0 && bad == n) bad = i;
        for (std::uint32_t f = 0; f < nfields; ++f) {
            switch (wid[f]) {
            case 1: col[f][i] = s[off[f]]; break;
            case 2: std::memcpy(col[f] + 2 * i, s + off[f], 2); break;
            case 4: std::memcpy(col[f] + 4 * i, s + off[f], 4); break;
            default: std::memcpy(col[f] + 8 * i, s + off[f], 8); break;
            }
        }
    }
    *first_bad = bad;
    return 0;
}

}  // extern "C"

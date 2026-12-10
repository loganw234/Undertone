// The learner of phase B, beside the detector core: model/learner.py in the fabric.
//
// The reference model is the authority: model/learner.py defines every count, every window and every
// coefficient this makes, and docs/rtl/learn.md says how the benches hold it to the model.
//
// WHAT IT DOES. It watches the frames the core takes and keeps the last B_TAPS of them. It is handed the
// index of each truth record the injector takes into its store, and nothing else of the record. For a
// record at j, with p the record before it and q the one after, and T the core's running taps:
//
//     label 0   frames j-T .. j-1   judged when the core's next index is j
//     label 1   frames j .. j+T-1   judged when the core's next index is j + T
//
// a window is taken (added to its label's sum, its count up by one) or skipped and counted:
//
//     label 0   START  j < T      BUSY  p exists and j - p < 2T      FULL  its count is at its most
//     label 1   BUSY   p exists and j - p < T, or q exists and q - j < T      FULL  as label 0's
//
// At an index u the host names it makes the set D[c][k] = S1[k][c] n0 - S0[k][c] n1, quantised over the
// whole set (peak to COEFF_MAX, half to even), and writes it, with a head weight of 1, into the core's
// shadow through the core's own register port. The update is FINISHED when the core's next index is
// u + B_UPDATE_FRAMES and every write has been taken.
//
// WHEN, IN CLOCKS (docs/rtl/learn.md, sections 5 and 6):
//   - A label-0 window is judged at the first edge at which the core runs, its next index as the frame at
//     that edge leaves it is j, and the record is known; a label-1 window at the edge the index becomes
//     j + T. A truth record pushed at an edge is known at that edge, before its frame.
//   - A taken window is added a tap a clock, from the clock after its judgement, every channel at once.
//   - The update at u is MADE at the first edge at which the next index is u or more and either a record at
//     u or later is known or frame u has been taken: then no record at u can still come.
//   - THE SNAPSHOT is a copy of the sums, a tap a clock. It starts two clocks after the edge the update is
//     made at when the next index there is u (that edge's windows are the update's, and their adds lead by
//     a clock), and one clock after when it is u + 1 (that edge's windows are not, and a read sees the
//     value before the edge that writes it). The counts are taken at that edge likewise.
//   - Then pass A: D from the copy and its peak. Then shadow_begin, and pass B: D again, the division and
//     the rounding, a coefficient written each time. Then the head weight.
//
// THE RESET (round 7, parcel RTL-E; docs/rtl/rtle.md, parts 2 and 5). The host's write of lrn_reset_at's upper
// word names reset(r). It is MADE at the edge that takes frame r, E_r, before the windows judged there: the
// counts are cleared at that edge. The sums are cleared at the edge after it, E_r + 1, from registers alone,
// before anything reads them: every tap but those a copy of an update at u <= r had still to read at E_r, which
// are cleared as the copy reads them. An add that writes a tap cleared at its edge adds to 0. A window that is
// the update's (judged at u or before) and still being added at E_r is kept, for the copy; any other being added
// is cancelled at E_r + 1, its write at E_r falling on a tap cleared there. Taken while an update runs, under any
// shape, and while a commit is scheduled. Refused, after REGISTER_ACCESS: CORE_STOPPED, RESET_PENDING, SWAP_INDEX.
// The clear a clock late is part 5's, for the clock (rtle.md, section 16): nothing reads the sums between E_r and
// E_r + 1 but where it is shown to read the same values.
//
// THE WHITENING (round 10, parcel RTL-W; docs/rtl/rtlw.md). The host writes lrn_order, 0 to B_ORDER_MAX, at any
// time; an update takes the order in force at its naming (`upd_p`), and one named at order p with 2p > T is
// refused LEARN_ORDER, after SWAP_INDEX. Each taken label-0 window also adds its in-window lag products to the
// LAG SUMS (`learn_lags`, below this module), whatever the order; the reset clears them with the sums, and an
// update's snapshot of them is taken at its copy's first read. At order 0 the engine is v1.0's line for line.
// At order 1 or 2 it goes from its copy to E_W, where `learn_whiten` (below) solves each channel's law, refused
// WHITEN_LAW where it cannot be made, and makes pass A's peak of the whitened set; then E_BEGIN; then E_W again
// for pass B, each coefficient written as E_DIVIDE writes one; then E_HEAD and E_END as v1.0's. With
// B_ORDER_MAX = 0 neither module is built and the learner is v1.0's datapath, its two rows aside.
//
// THE PORT (rtl/learn/learn_port.sv): the learner's writes go to the core's port in a clock where no host
// access is passed; while an update is unfinished the host's commit (commit_at's upper word), shadow_begin
// and shadow_data are held back and refused here, UPDATE_UNFINISHED.
//
// REFUSALS. A refused write changes nothing and latches the refusal's number in lrn_refusal; the first one
// since it was cleared is kept, a later one sets refused_again. The order of an update's checks is the
// chain of `wcode` below, read upward.
//
// EVERY OUTPUT IS A REGISTER, so that this module can be synthesised alone, out of context.
//
// WHAT IT DOES NOT DO, each a stated limit of docs/rtl/learn.md: it does not check the truth port's
// contract (strictly ascending indexes, none behind the core's next index, the store not overfull); it
// meets B_UPDATE_FRAMES only at the chain's rate; nothing here has met a synthesis tool.
`timescale 1ns / 1ps

// keep_hierarchy (round 7, part 5): synthesis may not merge this module's logic with its neighbours', so no cell of
// it is named under another block and placed by that block's pblock. It changes synthesis, not function.
(* keep_hierarchy = "yes" *)
module learn #(
    parameter int SAMPLE_BITS     = 16,
    parameter int CHANNELS        = 1,
    // the build's bounds: what this build can hold. None may pass the definition's.
    parameter int B_TAPS          = undertone_pkg::MAX_TAPS,
    parameter int B_COUNT_BITS    = undertone_pkg::LEARN_COUNT_BITS,
    parameter int B_UPDATE_FRAMES = undertone_pkg::LEARN_UPDATE_FRAMES,
    parameter int B_ORDER_MAX     = undertone_pkg::LEARN_ORDER_MAX         // round 10: the most order it whitens by
) (
    input  logic                                        clk,
    input  logic                                        rst,               // synchronous, active high
    // the frames offered to the core: the same wires as the core's in_valid and in_frame
    input  logic                                        in_valid,
    input  logic [CHANNELS*SAMPLE_BITS-1:0]             in_frame,
    // the core's state, as its registers hold it before this edge
    input  logic                                        core_running,
    input  logic [undertone_pkg::SCORE_INDEX_BITS-1:0]  core_next_index,
    input  logic [undertone_pkg::BUS_WORD_BITS-1:0]     core_taps,
    input  logic [undertone_pkg::BUS_WORD_BITS-1:0]     core_filters,
    input  logic [undertone_pkg::BUS_WORD_BITS-1:0]     core_rows,
    input  logic [undertone_pkg::BUS_WORD_BITS-1:0]     core_pool,
    input  logic [undertone_pkg::BUS_WORD_BITS-1:0]     core_score_shift,
    input  logic                                        core_rect_abs,
    input  logic                                        core_no_hidden,
    input  logic                                        core_commit,       // a commit is scheduled
    input  logic [undertone_pkg::SCORE_INDEX_BITS-1:0]  core_commit_at,
    input  logic                                        core_partial,      // a stream of weight words is begun and not whole
    input  logic                                        core_closed,       // the shadow is closed after a swap
    // a truth record taken by the injector at this edge: its index alone
    input  logic                                        truth_valid,
    input  logic [undertone_pkg::TRUTH_INDEX_BITS-1:0]  truth_index,
    // the host's register port, as every block sees it
    input  logic                                        reg_valid,
    input  logic                                        reg_we,
    input  logic [undertone_pkg::BUS_ADDRESS_BITS-1:0]  reg_addr,
    input  logic [undertone_pkg::BUS_WORD_BITS-1:0]     reg_wdata,
    output logic [undertone_pkg::BUS_WORD_BITS-1:0]     reg_rdata,
    // from learn_port, at this edge
    input  logic                                        port_hold,         // an update is named and not finished
    input  logic                                        port_intercept,    // the host's write is held back from the core
    input  logic                                        port_host,         // the host's access has the core's port
    // to learn_port
    output logic                                        hold_q,            // unfinished, unless a frame now finishes it
    output logic                                        hold_end_q,        // a frame taken now finishes it
    output logic                                        lw_valid,          // the learner's own write to the core's port
    output logic [undertone_pkg::BUS_ADDRESS_BITS-1:0]  lw_addr,
    output logic [undertone_pkg::BUS_WORD_BITS-1:0]     lw_wdata
);
    import undertone_pkg::*;

    // ------------------------------------------------------------------ widths: model.learner.widths, as closed forms
    // With N count bits a label takes at most 2^N - 1 windows, so a sum needs S + N bits, a product of a sum
    // and a count S + 2N, D = S1 n0 - S0 n1 one more, and |D|, the peak and a remainder S + 2N unsigned. For
    // N of 2 or more these are the fewest bits for the model's ranges (docs/rtl/learn.md, row L1).
    localparam int S      = SAMPLE_BITS;
    localparam int N      = B_COUNT_BITS;
    localparam int W_SUM  = S + N;
    localparam int W_D    = S + 2 * N + 1;
    localparam int W_MAG  = S + 2 * N;
    localparam int QB     = $clog2(COEFF_MAX + 1);              // a quotient's bits: |q| <= COEFF_MAX
    localparam int W_X    = W_MAG + QB;                         // |D| * COEFF_MAX
    localparam int WORD   = BUS_WORD_BITS;
    localparam int WBYTES = BUS_WORD_BITS / 8;
    localparam int IDX    = SCORE_INDEX_BITS;
    localparam int NSUM   = B_TAPS * CHANNELS;                  // tap k, channel c at k*CHANNELS + c
    localparam int TQ     = MAX_INJECT_PENDING + 4;             // the truth store (docs/rtl/learn.md, row L11)
    localparam int TQB    = $clog2(TQ);
    localparam int TB     = $clog2(B_TAPS + 1);
    localparam int AB     = (B_TAPS > 1) ? $clog2(B_TAPS) : 1;
    localparam int VB     = $clog2(NSUM + 2);
    localparam int CB     = (CHANNELS > 1) ? $clog2(CHANNELS) : 1;
    localparam int CODE_BITS = 8;                               // a refusal's number, as core.sv and inject.sv type it

    localparam logic [N-1:0]     COUNT_MAX = '1;
    localparam logic [IDX:0]     INDEX_TOP = {1'b0, {IDX{1'b1}}};    // the index field's most
    localparam logic [W_X-1:0]   CMAX      = COEFF_MAX;
    localparam logic signed [W_SUM-1:0] SUM_ZERO = '0;          // a signed 0, so an add onto it stays signed
    localparam logic [CODE_BITS-1:0] C_ACCESS     = REFUSAL_REGISTER_ACCESS;
    localparam logic [CODE_BITS-1:0] C_STOPPED    = REFUSAL_CORE_STOPPED;
    localparam logic [CODE_BITS-1:0] C_UNFINISHED = REFUSAL_UPDATE_UNFINISHED;
    localparam logic [CODE_BITS-1:0] C_SHAPE      = REFUSAL_SWAP_SHAPE;
    localparam logic [CODE_BITS-1:0] C_PENDING    = REFUSAL_SWAP_PENDING;
    localparam logic [CODE_BITS-1:0] C_INDEX      = REFUSAL_SWAP_INDEX;
    localparam logic [CODE_BITS-1:0] C_COUNT      = REFUSAL_WEIGHT_COUNT;
    localparam logic [CODE_BITS-1:0] C_QUANTISE   = REFUSAL_QUANTISE_INPUT;
    localparam logic [CODE_BITS-1:0] C_RPENDING   = REFUSAL_RESET_PENDING;
    localparam logic [CODE_BITS-1:0] C_ORDER      = REFUSAL_LEARN_ORDER;         // round 10
    localparam logic [CODE_BITS-1:0] C_WHITEN     = REFUSAL_WHITEN_LAW;          // round 10
    localparam int OB   = (B_ORDER_MAX > 0) ? $clog2(B_ORDER_MAX + 1) : 1;      // an order's bits
    localparam int W_RL = N + 2 * S + 6;                                         // a lag sum (learn_lags)

    // the engine's states
    localparam logic [2:0] E_IDLE = 3'd0, E_COPY = 3'd1, E_PEAK = 3'd2, E_BEGIN = 3'd3, E_DIVIDE = 3'd4,
                           E_HEAD = 3'd5, E_END = 3'd6;
    localparam logic [2:0] E_W = 3'd7;                                           // round 10: the whitening

    initial begin
        if (B_TAPS < 1 || B_TAPS > MAX_TAPS || B_COUNT_BITS < 2 || B_COUNT_BITS > LEARN_COUNT_BITS
                || B_UPDATE_FRAMES < 1 || B_UPDATE_FRAMES > LEARN_UPDATE_FRAMES) begin
            $fatal(1, "learn: a build bound is outside the definition's, or is a count of 1 bit or an update time of 0");
        end
        if (REG_LRN_UPDATE_AT_WORDS != 2 || REG_LRN_RESET_AT_WORDS != 2 || REG_LRN_COUNT0_WORDS != 1 || REG_LRN_COUNT1_WORDS != 1
                || REG_LRN_SKIP_START_WORDS != 2 || REG_LRN_SKIP_BUSY_WORDS != 2 || REG_LRN_SKIP_FULL_WORDS != 2
                || REG_LRN_MADE_WORDS != 2 || REG_LRN_UNMADE_WORDS != 2 || REG_LRN_EARLY_WORDS != 2
                || IDX != 2 * WORD || TRUTH_INDEX_BITS != IDX || N > WORD
                || COEFF_MAX > (1 << (COEFF_BITS - 1)) - 1 || REG_COMMIT_AT_WORDS != 2) begin
            $fatal(1, "learn: the register map no longer fits the learner's values");
        end
        if (B_ORDER_MAX < 0 || B_ORDER_MAX > LEARN_ORDER_MAX || REG_LRN_ORDER_WORDS != 1 || REG_LRN_CAP_ORDER_WORDS != 1) begin
            $fatal(1, "learn: the order bound is outside the definition's, or the order's rows are not one word");
        end
    end

    // ------------------------------------------------------------------ state
    // the delay buffer: the last B_TAPS frames the core took, frame f at slot f modulo B_TAPS
    logic [CHANNELS*S-1:0]   dbuf [0:B_TAPS-1];
    logic [AB-1:0]           bw;                   // the slot of the next frame taken
    // the live sums and their copy
    logic signed [W_SUM-1:0] sum0 [0:NSUM-1];
    logic signed [W_SUM-1:0] sum1 [0:NSUM-1];
    logic signed [W_SUM-1:0] cpy0 [0:NSUM-1];
    logic signed [W_SUM-1:0] cpy1 [0:NSUM-1];
    logic [N-1:0]            cnt0, cnt1;
    // the truth store: indexes in order; tw the next push, t0 the label-0 cursor, t1 the label-1 cursor
    logic [IDX-1:0]          tq [0:TQ-1];
    logic [TQB-1:0]          tw, t0, t1;
    logic [IDX-1:0]          last_idx, prev0, prev1;
    logic                    have_any, prev0_ok, prev1_ok;
    // the add of a taken window
    logic                    acc_on, acc_lab;
    logic [TB-1:0]           acc_k;
    logic [AB-1:0]           acc_a;
    logic [IDX-1:0]          acc_n;                // the next index the window being added was judged at
    // the reset
    logic [WORD-1:0]         rs_lo;                // lrn_reset_at's lower word, as written
    logic [IDX-1:0]          rs_r;                 // the index of the reset named and not made
    logic                    rs_named;             // a reset is named and not made
    logic                    rs_eq;                // a reset is named and the next index is its r: a frame taken makes it
    logic                    rs_follow;            // each tap the copy reads is cleared at that edge
    // the reset's clear of the sums, made a clock after the reset from what these held at its edge (part 5)
    logic                    rc_on;                // a reset was made at the last edge: its clear is at this one
    logic                    rc_was;               // the engine was in its copy at the last edge
    logic                    rc_keep;              // the window being added at the last edge was judged at upd_u or before
    logic [TB-1:0]           rc_next, rc_t;        // the taps the copy had read after the last edge, and T there
    // the update
    logic [WORD-1:0]         upd_lo;               // lrn_update_at's lower word, as written
    logic [IDX-1:0]          upd_u, upd_uf;
    logic                    upd_taken, upd_made, upd_done, upd_set;
    logic                    last_made, last_unmade;
    logic [N-1:0]            n0s, n1s;
    logic [2:0]              eng;
    logic                    cp_wait;
    logic [TB-1:0]           cp_k;
    // the D pipeline: operands, products, difference
    logic [VB-1:0]           is_n, got_n;
    logic [CB-1:0]           is_c;
    logic [TB-1:0]           is_k;
    logic                    da_v, db_v, dc_v;
    logic signed [W_D-1:0]   da_s0, da_s1, db_p0, db_p1, dc_d;
    logic [W_MAG-1:0]        peak;
    // pass B's one value held, and the divider
    logic                    bf_v, bf_neg;
    logic [W_MAG-1:0]        bf_mag;
    logic                    dv_on, dv_rnd, dv_neg;
    logic [7:0]              dv_i;
    logic [W_X-1:0]          dv_x;
    logic [W_MAG-1:0]        dv_r;
    logic [QB-1:0]           dv_q;
    logic [VB-1:0]           wr_n;                 // coefficient words handed to the write register
    // the latch and the counters
    logic [CODE_BITS-1:0]    refusal;
    logic                    refused_again;
    logic [63:0]             c_start, c_busy, c_full, c_made, c_unmade, c_early;
    logic [WORD-1:0]         h_start, h_busy, h_full, h_made, h_unmade, h_early;   // each upper word, held by a read of its lower
    // round 10, the whitening: the order in force, the update's, and WHITEN_LAW at the finish
    logic [OB-1:0]           ord, upd_p;
    logic                    upd_law;
    // stage A of the lag products: a label-0 window's tap as the add reads it, x[k], x[k-1], x[k-2]; `sa_live`
    // says its products may reach the running lag sums, `sa_q` that they go to the snapshot; `sa_wl` and `sa_wq`
    // are the same two for the window being added (docs/rtl/rtlw.md, section 4)
    logic                    sa_v, sa_live, sa_q, sa_wl, sa_wq;
    logic [CHANNELS*S-1:0]   sa_x0, sa_x1, sa_x2;
    logic                    wh_go_a, wh_go_b;     // the engine entered E_W from its copy, from E_BEGIN
    logic [(B_ORDER_MAX+1)*CHANNELS*W_RL-1:0] lg_q;    // the snapshot of the lag sums
    logic                    lg_busy;              // a product of the snapshot's still in flight
    logic                    wh_req, wh_refuse, wh_zero, wh_adone, wh_wv;
    logic [WORD-1:0]         wh_word;
    // the copy's first read, at which the lag sums' snapshot is taken; and a coefficient of pass B written
    wire                     snap_w  = (eng == E_COPY) && !cp_wait && (cp_k == '0);
    wire                     wh_take = (eng == E_W) && wh_wv && (!lw_valid || !port_host) && !core_closed;
    // the solve waits for the snapshot's last product: in flight in learn_lags, or of the window still being added
    wire                     lag_wait = lg_busy || (acc_on && !acc_lab && sa_wq);
    wire [TB-1:0]            t_now    = core_taps[TB-1:0];

    // ------------------------------------------------------------------ the frame, the truth, the windows, the update, the writes
    always @(posedge clk) begin : ctl
        logic                    take, k0, k1, kq, fire0, fire1, o0_start, o0_busy, o0_full, o1_busy, o1_full;
        logic                    take0, take1, wfree, wtaken, issue, fin, make, named, qlatch, clear, again_n;
        logic                    w_blk, w_ulo, w_uhi, w_rfs, w_commit_hi, pend_n, shape_ok;
        logic                    x_access, x_stopped, x_unfinished, x_shape, x_pending, x_index, x_count;
        logic                    taken_n, done_n;
        logic                    w_rlo, w_rhi, x_rstopped, x_rpending, x_rindex, rnamed, rs_now, copying;
        logic                    rc_old, fol_on, fol_at, rc_at, acc_cut, acc_go;
        logic [N-1:0]            cl0, cl1;
        logic [TB-1:0]           copy_next;
        logic [IDX-1:0]          r_new;
        logic [IDX-1:0]          idx_n, j0, j1, jq, u_new, uf_n;
        logic [IDX:0]            wide;
        logic [TQB-1:0]          tw1, t11, d0, dw;
        logic [AB-1:0]           bw_n, base;
        logic [TB-1:0]           T;
        logic [VB-1:0]           NV;
        logic [CODE_BITS-1:0]    wcode, ref_n;
        logic [N-1:0]            cnt0_n, cnt1_n;
        logic [W_MAG-1:0]        mag, peak_n;
        logic signed [W_D-1:0]   negd;
        logic [W_X-1:0]          xx, xs;
        logic [W_MAG:0]          tt, tr, twice;
        logic [QB:0]             qp;
        logic signed [WORD-1:0]  qw;
        logic [1:0]              add_busy, add_full;
        logic                    w_ord, x_order, x_ordw, wlatch;              // round 10

        if (rst) begin
            bw <= '0;
            for (int i = 0; i < NSUM; i++) begin
                sum0[i] <= '0; sum1[i] <= '0; cpy0[i] <= '0; cpy1[i] <= '0;
            end
            cnt0 <= '0; cnt1 <= '0;
            tw <= '0; t0 <= '0; t1 <= '0;
            last_idx <= '0; prev0 <= '0; prev1 <= '0; have_any <= 1'b0; prev0_ok <= 1'b0; prev1_ok <= 1'b0;
            acc_on <= 1'b0; acc_lab <= 1'b0; acc_k <= '0; acc_a <= '0; acc_n <= '0;
            rs_lo <= '0; rs_r <= '0; rs_named <= 1'b0; rs_eq <= 1'b0; rs_follow <= 1'b0;
            rc_on <= 1'b0; rc_was <= 1'b0; rc_keep <= 1'b0; rc_next <= '0; rc_t <= '0;
            upd_lo <= '0; upd_u <= '0; upd_uf <= '0;
            upd_taken <= 1'b0; upd_made <= 1'b0; upd_done <= 1'b0; upd_set <= 1'b0;
            last_made <= 1'b0; last_unmade <= 1'b0; n0s <= '0; n1s <= '0;
            eng <= E_IDLE; cp_wait <= 1'b0; cp_k <= '0;
            is_n <= '0; got_n <= '0; is_c <= '0; is_k <= '0;
            da_v <= 1'b0; db_v <= 1'b0; dc_v <= 1'b0;
            da_s0 <= '0; da_s1 <= '0; db_p0 <= '0; db_p1 <= '0; dc_d <= '0; peak <= '0;
            bf_v <= 1'b0; bf_neg <= 1'b0; bf_mag <= '0;
            dv_on <= 1'b0; dv_rnd <= 1'b0; dv_neg <= 1'b0; dv_i <= '0; dv_x <= '0; dv_r <= '0; dv_q <= '0;
            wr_n <= '0;
            lw_valid <= 1'b0; lw_addr <= '0; lw_wdata <= '0;
            refusal <= '0; refused_again <= 1'b0;
            c_start <= '0; c_busy <= '0; c_full <= '0; c_made <= '0; c_unmade <= '0; c_early <= '0;
            hold_q <= 1'b0; hold_end_q <= 1'b0;
            ord <= '0; upd_p <= '0; upd_law <= 1'b0; wh_go_a <= 1'b0; wh_go_b <= 1'b0;
            sa_v <= 1'b0; sa_live <= 1'b0; sa_q <= 1'b0; sa_wl <= 1'b0; sa_wq <= 1'b0; sa_x0 <= '0; sa_x1 <= '0; sa_x2 <= '0;
        end else begin
            T     = core_taps[TB-1:0];
            NV    = T * CHANNELS;
            take  = in_valid && core_running;
            idx_n = core_next_index + (take ? 1 : 0);

            // ---- the reset: made at the edge that takes frame r; rs_eq says the next index is r ----
            rs_now    = rs_eq && take;
            copying   = (eng == E_COPY) && !cp_wait;            // the copy reads tap cp_k at this edge
            copy_next = copying ? cp_k + 1'b1 : '0;             // the taps the copy has read, after this edge
            cl0 = rs_now ? '0 : cnt0;                           // the counts this edge's windows are judged against
            cl1 = rs_now ? '0 : cnt1;

            // ---- a reset made at the last edge, E_r, clears the sums at this one, from registers alone (part 5) ----
            // A copy of an update at u <= r was running at E_r, or began there with no wait (an update at r made a
            // frame late): the engine was in its copy, or is in it now with tap 0 next and no wait, which only a
            // make at E_r with its next index past u leaves. That is copy_old as E_r had it.
            rc_old  = rc_was || ((eng == E_COPY) && !cp_wait && (cp_k == '0));
            fol_on  = rs_follow || (rc_on && rc_old);           // the clear that follows the copy, from E_r + 1
            // the add in progress at E_r, if not the update's, is cancelled here: a continuing add is past tap 0
            acc_cut = rc_on && acc_on && (acc_k != '0) && !(rc_old && rc_keep);
            acc_go  = acc_on && !acc_cut;

            // ---- the frame into the delay buffer ----
            bw_n = bw;
            if (take) begin
                dbuf[bw] <= in_frame;
                bw_n = (bw == B_TAPS - 1) ? '0 : bw + 1'b1;
            end
            bw <= bw_n;

            // ---- the truth: a record pushed at this edge is known at this edge ----
            tw1 = (tw == TQ - 1) ? '0 : tw + 1'b1;
            t11 = (t1 == TQ - 1) ? '0 : t1 + 1'b1;
            d0  = (t0 >= t1) ? t0 - t1 : t0 + TQ - t1;          // how far the label-0 cursor is past the label-1 cursor
            dw  = (tw >= t1) ? tw - t1 : tw + TQ - t1;          // how many records are held
            k0  = (d0 < dw) || ((d0 == dw) && truth_valid);
            k1  = (dw != 0) || truth_valid;
            kq  = (dw > 1) || ((dw == 1) && truth_valid);
            j0  = (t0 == tw) ? truth_index : tq[t0];
            j1  = (t1 == tw) ? truth_index : tq[t1];
            jq  = (t11 == tw) ? truth_index : tq[t11];
            if (truth_valid) begin
                tq[tw]   <= truth_index;
                tw       <= tw1;
                last_idx <= truth_index;
                have_any <= 1'b1;
            end

            // ---- the judgements: label 0 of the record at t0, label 1 of the record at t1 ----
            fire0 = core_running && k0 && (j0 == idx_n);
            wide  = {1'b0, j1} + T;
            fire1 = core_running && k1 && (wide == {1'b0, idx_n});
            o0_start = (j0 < T);
            o0_busy  = prev0_ok && ((j0 - prev0) < 2 * T);
            o0_full  = (cl0 == COUNT_MAX);
            o1_busy  = (prev1_ok && ((j1 - prev1) < T)) || (kq && ((jq - j1) < T));
            o1_full  = (cl1 == COUNT_MAX);
            take0 = fire0 && !o0_start && !o0_busy && !o0_full;
            take1 = fire1 && !o1_busy && !o1_full;
            add_busy = (fire0 && !o0_start && o0_busy) + (fire1 && o1_busy);
            add_full = (fire0 && !o0_start && !o0_busy && o0_full) + (fire1 && !o1_busy && o1_full);
            if (fire0 && o0_start) c_start <= c_start + 1;
            c_busy <= c_busy + add_busy;
            c_full <= c_full + add_full;
            if (fire0) begin
                t0 <= (t0 == TQ - 1) ? '0 : t0 + 1'b1;
                prev0 <= j0; prev0_ok <= 1'b1;
            end
            if (fire1) begin
                t1 <= t11;
                prev1 <= j1; prev1_ok <= 1'b1;
            end
            cnt0_n = cl0 + (take0 ? 1 : 0);
            cnt1_n = cl1 + (take1 ? 1 : 0);
            cnt0 <= cnt0_n;
            cnt1 <= cnt1_n;

            // ---- the reset's clears, both from registers and before any add: the tap the copy reads at this edge,
            // and the taps of the reset made at the last edge but those the copy had still to read there ----
            if (fol_on && copying) begin
                for (int c = 0; c < CHANNELS; c++) begin
                    sum0[cp_k*CHANNELS + c] <= '0;
                    sum1[cp_k*CHANNELS + c] <= '0;
                end
            end
            if (rc_on) begin
                for (int k = 0; k < B_TAPS; k++) begin
                    if (!rc_old || (k < rc_next) || (k >= rc_t)) begin
                        for (int c = 0; c < CHANNELS; c++) begin
                            sum0[k*CHANNELS + c] <= '0;
                            sum1[k*CHANNELS + c] <= '0;
                        end
                    end
                end
            end

            // ---- the add: a tap a clock, every channel at once, from the clock after the judgement. Written after the
            // clears, so at its own tap it wins over both; onto a tap either clear holds at this edge it adds to 0 ----
            fol_at = fol_on && copying && (cp_k == acc_k);
            rc_at  = rc_on && (!rc_old || (acc_k < rc_next) || (acc_k >= rc_t));
            if (acc_go) begin
                for (int c = 0; c < CHANNELS; c++) begin
                    if (acc_lab)
                        sum1[acc_k*CHANNELS + c] <= ((fol_at || rc_at) ? SUM_ZERO : sum1[acc_k*CHANNELS + c]) + $signed(dbuf[acc_a][c*S +: S]);
                    else
                        sum0[acc_k*CHANNELS + c] <= ((fol_at || rc_at) ? SUM_ZERO : sum0[acc_k*CHANNELS + c]) + $signed(dbuf[acc_a][c*S +: S]);
                end
                acc_a <= (acc_a == B_TAPS - 1) ? '0 : acc_a + 1'b1;
                acc_k <= acc_k + 1'b1;
                if (acc_k == T - 1) acc_on <= 1'b0;
            end
            if (acc_cut) acc_on <= 1'b0;                        // a window begun at this edge still starts, below
            if (take0 || take1) begin
                // tap 0 is the window's oldest frame: T frames before the slot the next frame goes to
                base = (bw_n >= T) ? bw_n - T : bw_n + B_TAPS - T;
                acc_on  <= 1'b1;
                acc_lab <= take1;
                acc_k   <= '0;
                acc_a   <= base;
                acc_n   <= idx_n;
            end

            // ---- round 10, stage A of the lag products: the label-0 tap the add reads at this edge, with the two
            // before it in its window (0 before tap 0). The reset's clear, rc_on, leaves no product of a window
            // begun before it live; the snapshot's edge, snap_w, gives each product in flight and the window being
            // added the snapshot's flag as their live flag stood before this edge (docs/rtl/rtlw.md, section 4) ----
            sa_v <= acc_go && !acc_lab;
            if (acc_go && !acc_lab) begin
                sa_x0 <= dbuf[acc_a];
                sa_x1 <= (acc_k == '0) ? '0 : sa_x0;
                sa_x2 <= (acc_k == '0) ? '0 : sa_x1;
                if (acc_k == '0) begin
                    sa_live <= 1'b1;
                    sa_q    <= 1'b0;
                    sa_wl   <= 1'b1;
                    sa_wq   <= 1'b0;
                end else begin
                    sa_live <= sa_wl && !rc_on;
                    sa_q    <= snap_w ? sa_wl : sa_wq;
                    if (rc_on)  sa_wl <= 1'b0;
                    if (snap_w) sa_wq <= sa_wl;
                end
            end else if (snap_w) begin
                sa_wq <= 1'b0;
            end

            // ---- the write register: taken at an edge where no host access has the port ----
            wtaken = lw_valid && !port_host;
            wfree  = !lw_valid || wtaken;
            if (wtaken) lw_valid <= 1'b0;

            // ---- the finish: published at the edge the update stops being unfinished ----
            fin = upd_taken && !port_hold;
            qlatch = 1'b0;
            wlatch = 1'b0;
            taken_n = upd_taken;
            done_n  = upd_done;
            if (fin) begin
                taken_n = 1'b0;
                last_made   <= upd_set;
                last_unmade <= !upd_set;
                if (upd_set) c_made <= c_made + 1; else c_unmade <= c_unmade + 1;
                qlatch = !upd_set && !upd_law;
                wlatch = !upd_set && upd_law;                   // round 10: WHITEN_LAW, latched as QUANTISE_INPUT is
            end

            // ---- the host's write ----
            w_blk = reg_valid && reg_we && ({1'b0, reg_addr} >= BLOCK_LEARNER_FIRST) && ({1'b0, reg_addr} < BLOCK_LEARNER_END);
            w_ulo = w_blk && (reg_addr == REG_LRN_UPDATE_AT_OFFSET);
            w_uhi = w_blk && (reg_addr == REG_LRN_UPDATE_AT_OFFSET + WBYTES);
            w_rfs = w_blk && (reg_addr == REG_LRN_REFUSAL_OFFSET);
            w_commit_hi = reg_valid && reg_we && (reg_addr == REG_COMMIT_AT_OFFSET + WBYTES);
            w_rlo = w_blk && (reg_addr == REG_LRN_RESET_AT_OFFSET);
            w_rhi = w_blk && (reg_addr == REG_LRN_RESET_AT_OFFSET + WBYTES);
            w_ord = w_blk && (reg_addr == REG_LRN_ORDER_OFFSET);          // round 10
            u_new = {reg_wdata, upd_lo};
            r_new = {reg_wdata, rs_lo};
            shape_ok = (core_filters == 1) && (core_rows == CHANNELS) && !core_rect_abs && (core_pool == 1)
                       && (core_score_shift == 0) && core_no_hidden;
            pend_n   = core_commit && !(take && (core_next_index == core_commit_at));     // as the frame at this edge leaves it

            x_access     = w_blk && (!(w_ulo || w_uhi || w_rlo || w_rhi || w_rfs || w_ord) || (w_rfs && (reg_wdata != 0)));
            x_stopped    = w_uhi && !core_running;
            x_unfinished = w_uhi && port_hold;
            x_shape      = w_uhi && !shape_ok;
            x_pending    = w_uhi && pend_n;
            x_index      = w_uhi && ((u_new < idx_n) || ({1'b0, u_new} + B_UPDATE_FRAMES > INDEX_TOP));
            x_count      = w_uhi && core_partial;
            x_rstopped   = w_rhi && !core_running;
            x_rpending   = w_rhi && rs_named && !rs_now;          // as the frame at this edge leaves it
            x_rindex     = w_rhi && (r_new < idx_n);
            x_order      = w_uhi && (2 * ord > T);                // round 10: the band is the inverse only for T >= 2p
            x_ordw       = w_ord && (reg_wdata > B_ORDER_MAX);    // round 10: an order past this build's

            // THE ORDER in which an update's faults are named: read this chain upward. The last line that
            // fires wins, so REGISTER_ACCESS is named before everything and WEIGHT_COUNT after everything.
            wcode = '0;
            if (x_count)        wcode = C_COUNT;
            if (x_order)        wcode = C_ORDER;                // round 10: after SWAP_INDEX, as the model has it
            if (x_index)        wcode = C_INDEX;
            if (x_pending)      wcode = C_PENDING;
            if (x_shape)        wcode = C_SHAPE;
            if (x_unfinished)   wcode = C_UNFINISHED;
            if (x_stopped)      wcode = C_STOPPED;
            if (x_rindex)       wcode = C_INDEX;                // a reset's faults, read upward likewise
            if (x_rpending)     wcode = C_RPENDING;
            if (x_rstopped)     wcode = C_STOPPED;
            if (x_ordw)         wcode = C_ORDER;                // round 10: a write of lrn_order's one fault
            if (x_access)       wcode = C_ACCESS;
            if (port_intercept) wcode = C_UNFINISHED;           // a write to the core's rows, held back
            if (port_intercept && w_commit_hi) c_early <= c_early + 1;

            if (w_ulo && wcode == '0) upd_lo <= reg_wdata;
            if (w_rlo && wcode == '0) rs_lo <= reg_wdata;
            if (w_ord && wcode == '0) ord <= reg_wdata[OB-1:0];    // round 10: taken at any time
            rnamed = w_rhi && (wcode == '0);
            named = w_uhi && (wcode == '0);
            uf_n  = upd_uf;
            if (named) begin
                taken_n = 1'b1;
                done_n  = 1'b0;
                uf_n    = u_new + B_UPDATE_FRAMES;
                upd_u   <= u_new;
                upd_uf  <= uf_n;
                upd_made <= 1'b0;
                upd_set  <= 1'b0;
            end
            if (named) upd_p <= ord;

            // ---- the make: the next index is u or more, and no record at u can still come ----
            make = taken_n && !(named ? 1'b0 : upd_made) && core_running
                   && (idx_n >= (named ? u_new : upd_u))
                   && ((have_any && (last_idx >= (named ? u_new : upd_u))) || (truth_valid && (truth_index >= (named ? u_new : upd_u)))
                       || (idx_n > (named ? u_new : upd_u)));

            // ---- the engine ----
            issue = 1'b0;
            // the D pipeline moves every clock
            db_v  <= da_v;
            dc_v  <= db_v;
            db_p1 <= da_s1 * $signed({{(W_D-N){1'b0}}, n0s});
            db_p0 <= da_s0 * $signed({{(W_D-N){1'b0}}, n1s});
            dc_d  <= db_p1 - db_p0;
            negd   = -dc_d;
            mag    = dc_d[W_D-1] ? negd[W_MAG-1:0] : dc_d[W_MAG-1:0];
            peak_n = peak;
            case (eng)
                E_COPY: begin
                    if (cp_wait) begin
                        cp_wait <= 1'b0;
                    end else begin
                        for (int c = 0; c < CHANNELS; c++) begin
                            cpy0[cp_k*CHANNELS + c] <= sum0[cp_k*CHANNELS + c];
                            cpy1[cp_k*CHANNELS + c] <= sum1[cp_k*CHANNELS + c];
                        end
                        cp_k <= cp_k + 1'b1;
                        if (cp_k == T - 1) eng <= (upd_p == '0) ? E_PEAK : E_W;
                    end
                end
                E_PEAK: begin
                    issue = (is_n < NV);
                    if (dc_v) begin
                        if (mag > peak) peak_n = mag;
                        peak  <= peak_n;
                        got_n <= got_n + 1'b1;
                        if (got_n + 1 == NV) begin
                            if (peak_n == 0) begin
                                done_n = 1'b1;              // QUANTISE_INPUT: no set, and the shadow is left as it was
                                upd_set <= 1'b0;
                                eng <= E_IDLE;
                            end else begin
                                upd_set <= 1'b1;
                                eng <= E_BEGIN;
                            end
                        end
                    end
                end
                E_BEGIN: begin
                    if (wfree && !core_closed) begin
                        lw_valid <= 1'b1;
                        lw_addr  <= REG_SHADOW_BEGIN_OFFSET;
                        lw_wdata <= NV + 1;
                        is_n <= '0; is_c <= '0; is_k <= '0;
                        eng  <= (upd_p == '0) ? E_DIVIDE : E_W;
                    end
                end
                E_W: begin
                    // round 10: the whitening, learn_whiten's. From the copy: the solve, then pass A, D issued as
                    // it asks; from E_BEGIN: pass B, each coefficient written as E_DIVIDE writes one
                    issue = wh_req && (is_n < NV);
                    if (wh_refuse) begin
                        done_n = 1'b1;              // WHITEN_LAW: no set, and the shadow is left as it was
                        upd_set <= 1'b0;
                        upd_law <= 1'b1;
                        eng <= E_IDLE;
                    end else if (wh_zero) begin
                        done_n = 1'b1;              // QUANTISE_INPUT: the whitened set is all zero
                        upd_set <= 1'b0;
                        eng <= E_IDLE;
                    end else if (wh_adone) begin
                        upd_set <= 1'b1;
                        eng <= E_BEGIN;
                    end else if (wh_wv && wfree && !core_closed) begin
                        lw_valid <= 1'b1;
                        lw_addr  <= REG_SHADOW_DATA_OFFSET;
                        lw_wdata <= wh_word;
                        wr_n     <= wr_n + 1'b1;
                        if (wr_n + 1 == NV) eng <= E_HEAD;
                    end
                end
                E_DIVIDE: begin
                    // the producer: the next value's D while the divider works on this one
                    issue = (is_n < NV) && !bf_v && !da_v && !db_v && !dc_v;
                    if (dc_v) begin
                        bf_v   <= 1'b1;
                        bf_mag <= mag;
                        bf_neg <= dc_d[W_D-1];
                    end
                    // the divider: |D| * COEFF_MAX / peak, a quotient bit a clock, then the rounding
                    if (!dv_on && bf_v) begin
                        xx     = bf_mag * CMAX;
                        dv_x  <= xx;
                        xs     = xx >> QB;
                        dv_r  <= xs[W_MAG-1:0];
                        dv_q  <= '0;
                        dv_i  <= QB;
                        dv_neg <= bf_neg;
                        dv_on <= 1'b1;
                        dv_rnd <= 1'b0;
                        bf_v  <= 1'b0;
                    end else if (dv_on && !dv_rnd) begin
                        tt = {dv_r, dv_x[dv_i - 1]};
                        if (tt >= {1'b0, peak}) begin
                            tr    = tt - {1'b0, peak};
                            dv_r <= tr[W_MAG-1:0];
                            dv_q <= {dv_q[QB-2:0], 1'b1};
                        end else begin
                            dv_r <= tt[W_MAG-1:0];
                            dv_q <= {dv_q[QB-2:0], 1'b0};
                        end
                        dv_i <= dv_i - 1'b1;
                        if (dv_i == 1) dv_rnd <= 1'b1;
                    end else if (dv_on && dv_rnd && wfree && !core_closed) begin
                        // THE ROUNDING: one more when twice the remainder passes the peak, or equals it with
                        // the quotient odd; then the sign. Half to even is odd-symmetric.
                        twice = {dv_r, 1'b0};
                        qp    = {1'b0, dv_q} + (((twice > {1'b0, peak}) || ((twice == {1'b0, peak}) && dv_q[0])) ? 1 : 0);
                        qw    = dv_neg ? -$signed({{(WORD-QB-1){1'b0}}, qp}) : $signed({{(WORD-QB-1){1'b0}}, qp});
                        lw_valid <= 1'b1;
                        lw_addr  <= REG_SHADOW_DATA_OFFSET;
                        lw_wdata <= qw;
                        dv_on  <= 1'b0;
                        dv_rnd <= 1'b0;
                        wr_n   <= wr_n + 1'b1;
                        if (wr_n + 1 == NV) eng <= E_HEAD;
                    end
                end
                E_HEAD: begin
                    if (wfree && !core_closed) begin
                        lw_valid <= 1'b1;
                        lw_addr  <= REG_SHADOW_DATA_OFFSET;
                        lw_wdata <= 1;                      // the matched filter's head weight
                        eng <= E_END;
                    end
                end
                E_END: begin
                    if (!lw_valid) begin                    // the last write has been taken
                        done_n = 1'b1;
                        eng <= E_IDLE;
                    end
                end
                default: ;
            endcase
            if (issue) begin
                da_v  <= 1'b1;
                da_s1 <= cpy1[is_k*CHANNELS + is_c];
                da_s0 <= cpy0[is_k*CHANNELS + is_c];
                is_n  <= is_n + 1'b1;
                if (is_k == T - 1) begin
                    is_k <= '0;
                    is_c <= is_c + 1'b1;
                end else begin
                    is_k <= is_k + 1'b1;
                end
            end else begin
                da_v <= 1'b0;
            end
            if (make) begin
                upd_made <= 1'b1;
                // the counts as they stand at u: after this edge's judgements when the next index is u here
                n0s <= (idx_n == (named ? u_new : upd_u)) ? cnt0_n : cnt0;
                n1s <= (idx_n == (named ? u_new : upd_u)) ? cnt1_n : cnt1;
                cp_wait <= (idx_n == (named ? u_new : upd_u));
                cp_k  <= '0;
                peak  <= '0;
                is_n  <= '0; is_c <= '0; is_k <= '0;
                got_n <= '0;
                wr_n  <= '0;
                bf_v  <= 1'b0;
                dv_on <= 1'b0;
                eng   <= E_COPY;
            end
            // round 10: WHITEN_LAW is the update's own; learn_whiten is started as the engine enters E_W
            if (make) upd_law <= 1'b0;
            wh_go_a <= copying && (cp_k == T - 1) && (upd_p != '0);
            wh_go_b <= (eng == E_BEGIN) && wfree && !core_closed && (upd_p != '0);
            upd_taken <= taken_n;
            upd_done  <= done_n;

            // what learn_port reads at the next edge: unfinished, unless a frame taken there finishes it
            hold_q     <= taken_n && !(done_n && (idx_n >= uf_n));
            hold_end_q <= done_n && ({1'b0, idx_n} + 1 >= {1'b0, uf_n});

            // ---- the latch: the first refusal since it was cleared ----
            clear   = w_rfs && (reg_wdata == 0);
            ref_n   = refusal;
            again_n = refused_again;
            if (clear) begin
                ref_n   = '0;
                again_n = 1'b0;
            end
            if (qlatch) begin
                if (ref_n == '0) ref_n = C_QUANTISE; else again_n = 1'b1;
            end
            if (wlatch) begin
                if (ref_n == '0) ref_n = C_WHITEN; else again_n = 1'b1;
            end
            if (wcode != '0) begin
                if (ref_n == '0) ref_n = wcode; else again_n = 1'b1;
            end
            refusal       <= ref_n;
            refused_again <= again_n;

            // ---- the reset: named and made here; its clear of the sums is at the next edge (above) ----
            // An update made now at its own index is of u = r + 1, and takes the cleared sums: its copy waits a clock.
            if (rs_now) rs_named <= 1'b0;
            if (rnamed) begin
                rs_named <= 1'b1;
                rs_r     <= r_new;
            end
            rs_eq <= rnamed ? (idx_n == r_new) : (rs_named && !rs_now && (idx_n == rs_r));
            // the follow is set a clock after the reset, if the copy it follows still runs; the copy's last tap ends it
            if (rc_on && rc_old && (eng == E_COPY)) rs_follow <= 1'b1;
            if (copying && (cp_k == T - 1)) rs_follow <= 1'b0;  // the copy's last tap: nothing left to follow
            rc_on   <= rs_now;
            rc_was  <= (eng == E_COPY);
            rc_keep <= (acc_n <= upd_u);
            rc_next <= copy_next;
            rc_t    <= T;
        end
    end

    // ------------------------------------------------------------------ the reads
    // A read sees the state before the edge that takes it. What is not a readable row answers 0.
    always @(posedge clk) begin : rd
        logic [WORD-1:0] st;
        logic            in_blk;
        if (rst) begin
            reg_rdata <= '0;
            h_start <= '0; h_busy <= '0; h_full <= '0; h_made <= '0; h_unmade <= '0; h_early <= '0;
        end else if (reg_valid && !reg_we) begin
            in_blk = ({1'b0, reg_addr} >= BLOCK_LEARNER_FIRST) && ({1'b0, reg_addr} < BLOCK_LEARNER_END);
            st = '0;
            st[REG_LRN_STATUS_NAMED_BIT]         = upd_taken && (core_next_index < upd_u);
            st[REG_LRN_STATUS_RUNNING_BIT]       = upd_taken && (core_next_index >= upd_u);
            st[REG_LRN_STATUS_MADE_BIT]          = last_made;
            st[REG_LRN_STATUS_UNMADE_BIT]        = last_unmade;
            st[REG_LRN_STATUS_REFUSED_BIT]       = (refusal != '0);
            st[REG_LRN_STATUS_REFUSED_AGAIN_BIT] = refused_again;
            st[REG_LRN_STATUS_RESET_NAMED_BIT]   = rs_named;
            reg_rdata <= '0;
            if (in_blk) begin
                if      (reg_addr == REG_LRN_UPDATE_AT_OFFSET)          reg_rdata <= upd_taken ? upd_u[WORD-1:0] : '0;
                else if (reg_addr == REG_LRN_UPDATE_AT_OFFSET + WBYTES) reg_rdata <= upd_taken ? upd_u[2*WORD-1:WORD] : '0;
                else if (reg_addr == REG_LRN_RESET_AT_OFFSET)           reg_rdata <= rs_named ? rs_r[WORD-1:0] : '0;
                else if (reg_addr == REG_LRN_RESET_AT_OFFSET + WBYTES)  reg_rdata <= rs_named ? rs_r[2*WORD-1:WORD] : '0;
                else if (reg_addr == REG_LRN_STATUS_OFFSET)             reg_rdata <= st;
                else if (reg_addr == REG_LRN_REFUSAL_OFFSET)            reg_rdata <= refusal;
                else if (reg_addr == REG_LRN_COUNT0_OFFSET)             reg_rdata <= cnt0;
                else if (reg_addr == REG_LRN_COUNT1_OFFSET)             reg_rdata <= cnt1;
                else if (reg_addr == REG_LRN_SKIP_START_OFFSET)          begin reg_rdata <= c_start[WORD-1:0];  h_start  <= c_start[2*WORD-1:WORD];  end
                else if (reg_addr == REG_LRN_SKIP_START_OFFSET + WBYTES) reg_rdata <= h_start;
                else if (reg_addr == REG_LRN_SKIP_BUSY_OFFSET)           begin reg_rdata <= c_busy[WORD-1:0];   h_busy   <= c_busy[2*WORD-1:WORD];   end
                else if (reg_addr == REG_LRN_SKIP_BUSY_OFFSET + WBYTES)  reg_rdata <= h_busy;
                else if (reg_addr == REG_LRN_SKIP_FULL_OFFSET)           begin reg_rdata <= c_full[WORD-1:0];   h_full   <= c_full[2*WORD-1:WORD];   end
                else if (reg_addr == REG_LRN_SKIP_FULL_OFFSET + WBYTES)  reg_rdata <= h_full;
                else if (reg_addr == REG_LRN_MADE_OFFSET)                begin reg_rdata <= c_made[WORD-1:0];   h_made   <= c_made[2*WORD-1:WORD];   end
                else if (reg_addr == REG_LRN_MADE_OFFSET + WBYTES)       reg_rdata <= h_made;
                else if (reg_addr == REG_LRN_UNMADE_OFFSET)              begin reg_rdata <= c_unmade[WORD-1:0]; h_unmade <= c_unmade[2*WORD-1:WORD]; end
                else if (reg_addr == REG_LRN_UNMADE_OFFSET + WBYTES)     reg_rdata <= h_unmade;
                else if (reg_addr == REG_LRN_EARLY_OFFSET)               begin reg_rdata <= c_early[WORD-1:0];  h_early  <= c_early[2*WORD-1:WORD];  end
                else if (reg_addr == REG_LRN_EARLY_OFFSET + WBYTES)      reg_rdata <= h_early;
                else if (reg_addr == REG_LRN_CAP_COUNT_BITS_OFFSET)      reg_rdata <= B_COUNT_BITS;
                else if (reg_addr == REG_LRN_CAP_UPDATE_FRAMES_OFFSET)   reg_rdata <= B_UPDATE_FRAMES;
                else if (reg_addr == REG_LRN_ORDER_OFFSET)               reg_rdata <= ord;
                else if (reg_addr == REG_LRN_CAP_ORDER_OFFSET)           reg_rdata <= B_ORDER_MAX;
            end
        end
    end

    // ------------------------------------------------------------------ round 10: the whitening's two modules
    // Built only where this build whitens; at order_max 0 their outputs are tied off and E_W is never entered.
    generate
        if (B_ORDER_MAX > 0) begin : whitening
            learn_lags #(
                .SAMPLE_BITS(SAMPLE_BITS), .CHANNELS(CHANNELS), .B_COUNT_BITS(B_COUNT_BITS), .B_ORDER_MAX(B_ORDER_MAX)
            ) u_lags (
                .clk(clk), .rst(rst), .sa_v(sa_v), .sa_live(sa_live), .sa_q(sa_q),
                .sa_x0(sa_x0), .sa_x1(sa_x1), .sa_x2(sa_x2), .rc_on(rc_on), .snap(snap_w),
                .q_out(lg_q), .busy(lg_busy)
            );
            learn_whiten #(
                .SAMPLE_BITS(SAMPLE_BITS), .CHANNELS(CHANNELS), .B_TAPS(B_TAPS), .B_COUNT_BITS(B_COUNT_BITS),
                .B_ORDER_MAX(B_ORDER_MAX)
            ) u_whiten (
                .clk(clk), .rst(rst), .go_a(wh_go_a), .go_b(wh_go_b), .t_in(t_now), .p_in(upd_p),
                .q_in(lg_q), .lag_busy(lag_wait),
                .d_req(wh_req), .d_v(dc_v), .d_val(dc_d),
                .refuse(wh_refuse), .zero(wh_zero), .a_done(wh_adone), .w_v(wh_wv), .w_word(wh_word), .w_take(wh_take)
            );
        end else begin : no_whitening
            assign lg_q      = '0;
            assign lg_busy   = 1'b0;
            assign wh_req    = 1'b0;
            assign wh_refuse = 1'b0;
            assign wh_zero   = 1'b0;
            assign wh_adone  = 1'b0;
            assign wh_wv     = 1'b0;
            assign wh_word   = '0;
        end
    endgenerate
endmodule


// ======================================================================================================== learn_lags
// THE LAG SUMS (round 10, parcel RTL-W; docs/rtl/rtlw.md, section 4). For each lag l = 0..B_ORDER_MAX and each
// channel c, R_l[c] is the sum over the taken label-0 windows of x[k][c] x[k-l][c], k = l..T-1: products inside
// one window only, `model.whiten.lag_products`. Stage A is learn's: a window's tap and the two before it, a tap a
// clock as the add reads them. Here each product is made (m1), held a clock (m2, for the multiplier's register)
// and lands in R at the next edge: three edges from stage A to R.
//
// THE RESET'S CLEAR, rc_on: R is 0 after that edge, whatever lands there, and no product in flight there is live
// after it (learn makes the window being added not live as well). THE SNAPSHOT Q is taken at the copy's first read,
// snap: Q is R as it stood before that edge with the live product landing there, and every product in flight
// there, and every later one of the window then being added, carries the snapshot's flag as its live flag stood
// before that edge; each such product lands in Q after it. So Q holds the windows whose add began before the
// copy's first read, as v1.0's copy holds them, and a reset before that read clears them as it clears v1.0's sums.
// `busy` says a product of the snapshot's is still in flight here.
//
// Widths: a product 2S bits; a lag sum N + 2S + 6 bits signed, the definition's 128 taps: |R_l| <= n T s^2 with
// n = 2^N - 1 windows, s = 2^(S-1) (R_0, unsigned, needs one bit fewer).
module learn_lags #(
    parameter int SAMPLE_BITS  = 16,
    parameter int CHANNELS     = 1,
    parameter int B_COUNT_BITS = undertone_pkg::LEARN_COUNT_BITS,
    parameter int B_ORDER_MAX  = undertone_pkg::LEARN_ORDER_MAX
) (
    input  logic                                                                     clk,
    input  logic                                                                     rst,
    input  logic                                                                     sa_v,
    input  logic                                                                     sa_live,
    input  logic                                                                     sa_q,
    input  logic [CHANNELS*SAMPLE_BITS-1:0]                                          sa_x0,
    input  logic [CHANNELS*SAMPLE_BITS-1:0]                                          sa_x1,
    input  logic [CHANNELS*SAMPLE_BITS-1:0]                                          sa_x2,
    input  logic                                                                     rc_on,
    input  logic                                                                     snap,
    output logic [(B_ORDER_MAX+1)*CHANNELS*(B_COUNT_BITS+2*SAMPLE_BITS+6)-1:0]       q_out,    // lag l, channel c at l*CHANNELS + c
    output logic                                                                     busy
);
    localparam int S    = SAMPLE_BITS;
    localparam int NLC  = (B_ORDER_MAX + 1) * CHANNELS;
    localparam int W_P  = 2 * S;
    localparam int W_RL = B_COUNT_BITS + 2 * S + 6;

    logic signed [W_P-1:0]  lm1 [0:NLC-1];
    logic signed [W_P-1:0]  lm2 [0:NLC-1];
    logic signed [W_RL-1:0] lr  [0:NLC-1];
    logic signed [W_RL-1:0] lq  [0:NLC-1];
    logic                   lm1_v, lm1_live, lm1_q, lm2_v, lm2_live, lm2_q;

    always @(posedge clk) begin : lags
        logic signed [W_P-1:0]  ad;
        logic [CHANNELS*S-1:0]  xl;
        if (rst) begin
            lm1_v <= 1'b0; lm1_live <= 1'b0; lm1_q <= 1'b0;
            lm2_v <= 1'b0; lm2_live <= 1'b0; lm2_q <= 1'b0;
            for (int i = 0; i < NLC; i++) begin
                lm1[i] <= '0; lm2[i] <= '0; lr[i] <= '0; lq[i] <= '0;
            end
        end else begin
            lm1_v    <= sa_v;
            lm1_live <= sa_live && !rc_on;
            lm1_q    <= snap ? sa_live : sa_q;
            lm2_v    <= lm1_v;
            lm2_live <= lm1_live && !rc_on;
            lm2_q    <= snap ? lm1_live : lm1_q;
            for (int l = 0; l <= B_ORDER_MAX; l++) begin
                xl = (l == 0) ? sa_x0 : ((l == 1) ? sa_x1 : sa_x2);
                for (int c = 0; c < CHANNELS; c++) begin
                    lm1[l*CHANNELS + c] <= $signed(sa_x0[c*S +: S]) * $signed(xl[c*S +: S]);
                    lm2[l*CHANNELS + c] <= lm1[l*CHANNELS + c];
                    ad = lm2[l*CHANNELS + c];
                    if (!(lm2_v && lm2_live)) ad = '0;
                    if (rc_on) lr[l*CHANNELS + c] <= '0;
                    else       lr[l*CHANNELS + c] <= lr[l*CHANNELS + c] + ad;
                    if (snap)                lq[l*CHANNELS + c] <= lr[l*CHANNELS + c] + ad;
                    else if (lm2_v && lm2_q) lq[l*CHANNELS + c] <= lq[l*CHANNELS + c] + lm2[l*CHANNELS + c];
                end
            end
        end
    end

    genvar gi;
    generate
        for (gi = 0; gi < NLC; gi++) begin : snapshot
            assign q_out[gi*W_RL +: W_RL] = lq[gi];
        end
    endgenerate
    assign busy = (sa_v && sa_q) || (lm1_v && lm1_q) || (lm2_v && lm2_q);
endmodule


// ====================================================================================================== learn_whiten
// THE SOLVE AND THE PASS AT ORDER 1 OR 2 (round 10, parcel RTL-W; docs/rtl/rtlw.md, sections 5 and 6), in exact
// integers, each channel in turn, from the snapshot of the lag sums:
//
//   r'_l = R_l u_l, u_l = prod_{m=0..p, m != l} (T - m)                       (`model.whiten.scale`)
//   p = 1: |r'_1| < r'_0, else WHITEN_LAW;                  A_1 = rhe(r'_1 2^F, r'_0)
//   p = 2: Delta = r'_0^2 - r'_1^2 > 0 and |N_2| < Delta, else WHITEN_LAW, with N_1 = r'_1 (r'_0 - r'_2) and
//          N_2 = r'_0 r'_2 - r'_1^2;                         A_m = rhe(N_m 2^F, Delta)
//   the triangle |A_2| < 2^F, A_1 + A_2 < 2^F, A_2 - A_1 < 2^F (A_2 = 0 at p = 1), else WHITEN_LAW
//   the band's entries G(l, M) = sum_{m=0..M} Alpha_m Alpha_{m+l}, l + M <= p, Alpha = (2^F, -A_1, -A_2)
//   under more than one channel: E_c = r'_0 G(0,p) + 2 sum_{l>=1} r'_l G(l,p-l); w_c = rhe(E_min 2^F, E_c); and
//          each entry becomes w_c G, so that Y = w_c D_w with no multiplication more a value
//
// rhe is half to even, made on the magnitude by one restoring divider, a quotient bit a clock, then the sign. The
// products are one multiplier's, an operand times a 17-bit limb of the other a clock. Then PASS A: each value of
// D_w (or Y), sum_j B[i][j] D[j], B[i][j] = G(|i-j|, M), M = min(i, j, T-1-i, T-1-j, p-|i-j|), a product a clock,
// D as the engine issues it on request, and the peak of |Y|; a peak of 0 is QUANTISE_INPUT. PASS B, after
// shadow_begin: each value made again and divided, |Y| COEFF_MAX / peak, rounded as the law is, then the sign; the
// word is offered to the engine, which writes it. Under one channel no weight is made and D_w itself is quantised:
// the set is `model.weights.quantise` of 2^F D_w, the model's, since the rounding compares twice the remainder
// with the peak and both scale by 2^F (docs/rtl/rtlw.md, the claims register, the RQ7 DECISION).
module learn_whiten #(
    parameter int SAMPLE_BITS  = 16,
    parameter int CHANNELS     = 1,
    parameter int B_TAPS       = undertone_pkg::MAX_TAPS,
    parameter int B_COUNT_BITS = undertone_pkg::LEARN_COUNT_BITS,
    parameter int B_ORDER_MAX  = undertone_pkg::LEARN_ORDER_MAX
) (
    input  logic                                                                     clk,
    input  logic                                                                     rst,
    input  logic                                                                     go_a,      // the engine entered E_W from its copy
    input  logic                                                                     go_b,      // the engine entered E_W from E_BEGIN
    input  logic [$clog2(B_TAPS+1)-1:0]                                              t_in,      // the running taps
    input  logic [((B_ORDER_MAX > 0) ? $clog2(B_ORDER_MAX+1) : 1)-1:0]               p_in,      // the update's order
    input  logic [(B_ORDER_MAX+1)*CHANNELS*(B_COUNT_BITS+2*SAMPLE_BITS+6)-1:0]       q_in,      // the snapshot
    input  logic                                                                     lag_busy,
    output logic                                                                     d_req,     // the engine issues a value of D at this edge
    input  logic                                                                     d_v,       // a value of D: channel by channel, tap 0 first
    input  logic signed [SAMPLE_BITS+2*B_COUNT_BITS:0]                               d_val,
    output logic                                                                     refuse,    // WHITEN_LAW, for a clock
    output logic                                                                     zero,      // pass A's peak is 0, for a clock
    output logic                                                                     a_done,    // pass A ended with a peak, for a clock
    output logic                                                                     w_v,       // pass B: a coefficient word to write
    output logic [undertone_pkg::BUS_WORD_BITS-1:0]                                  w_word,
    input  logic                                                                     w_take     // the engine writes it at this edge
);
    import undertone_pkg::*;

    // ---- widths (docs/rtl/rtlw.md, section 5's table), the definition's 128 taps ----
    localparam int S     = SAMPLE_BITS;
    localparam int N     = B_COUNT_BITS;
    localparam int C     = CHANNELS;
    localparam int L     = B_ORDER_MAX;
    localparam int LP1   = L + 1;
    localparam int NE    = LP1 * LP1;                       // the band's entries a channel, (l, M) at l*LP1 + M
    localparam int F     = LEARN_LAW_FRAC_BITS;
    localparam int TB    = $clog2(B_TAPS + 1);
    localparam int OB    = (L > 0) ? $clog2(L + 1) : 1;
    localparam int VB    = $clog2(B_TAPS * CHANNELS + 2);
    localparam int CB    = (C > 1) ? $clog2(C) : 1;
    localparam int WORD  = BUS_WORD_BITS;
    localparam int W_D   = S + 2 * N + 1;                   // v1.0's D, signed
    localparam int W_RL  = N + 2 * S + 6;                   // a lag sum, signed
    localparam int W_U   = $clog2(MAX_TAPS * (MAX_TAPS - 1) + 1);
    localparam int W_RP  = W_RL + W_U;                      // r'_l, signed
    localparam int W_OP  = W_RP + 1;                        // a multiplier's operand, signed: r'_0 - r'_2 the widest
    localparam int NLB   = (W_RP - 1 + 16) / 17;            // the limbs of the widest second operand, |r'_l|
    localparam int W_MP  = W_RP + 17 * NLB;                 // a product's magnitude
    localparam int QL    = F + 2;                           // the law's quotient bits: |a_m| < 2 where the check passes
    localparam int QWT   = F + 1;                           // a weight's: w <= 2^F
    localparam int QP    = $clog2(COEFF_MAX + 1);           // a coefficient's: |q| <= COEFF_MAX
    localparam int W_A   = QL + 2;                          // A_m, signed
    localparam int W_G   = 2 * F + 4;                       // G, signed: |G| <= 6 2^(2F) at p <= 2
    localparam int W_ENT = (C > 1) ? W_G + QWT : W_G;       // an entry of the pass: w G, or G under one channel
    localparam int W_Y   = ((C > 1) ? F : 0) + 2 * F + 2 * L + 2 * N + S + 1;   // Y, signed (D_w under one channel)
    localparam int W_PK  = W_Y - 1;                         // the peak of |Y|
    localparam int W_E   = (W_RP - 1) + 2 * F + 2 * L;      // E_c, unsigned
    localparam int DS1   = 2 * W_RP - 2;                    // the divisors: Delta's magnitude, E_c, the peak
    localparam int DS2   = (W_E > W_PK) ? W_E : W_PK;
    localparam int W_DVS = (DS1 > DS2) ? DS1 : DS2;
    localparam int DD1   = 2 * W_RP - 1 + F;                // the dividends: |N_m| 2^F, E_min 2^F, |Y| COEFF_MAX
    localparam int DD2   = ((W_E + F) > (W_PK + QP)) ? (W_E + F) : (W_PK + QP);
    localparam int W_DVD = (DD1 > DD2) ? DD1 : DD2;

    localparam logic [2:0] P_IDLE = 3'd0, P_LAG = 3'd1, P_SOLVE = 3'd2, P_A = 3'd3, P_WB = 3'd4, P_B = 3'd5;
    localparam logic [4:0] S_RP0 = 5'd0, S_RP1 = 5'd1, S_RP2 = 5'd2, S_SQ0 = 5'd3, S_SQ1 = 5'd4, S_R02 = 5'd5,
                           S_N1 = 5'd6, S_CHK = 5'd7, S_DA1 = 5'd8, S_DA2 = 5'd9, S_TRI = 5'd10, S_AA11 = 5'd11,
                           S_AA12 = 5'd12, S_AA22 = 5'd13, S_G = 5'd14, S_E0 = 5'd15, S_E1 = 5'd16, S_E2 = 5'd17,
                           S_EST = 5'd18, S_NEXT = 5'd19, S_EMIN = 5'd20, S_W = 5'd21, S_WG = 5'd22;
    localparam logic signed [W_A-1:0] ONE_A = {{(W_A-F-1){1'b0}}, 1'b1, {F{1'b0}}};             // 2^F
    localparam logic signed [W_G-1:0] ONE_G = {{(W_G-2*F-1){1'b0}}, 1'b1, {(2*F){1'b0}}};       // 2^(2F)
    localparam logic [QP-1:0]         QMAX  = COEFF_MAX;

    // ---- state ----
    logic [2:0]               ph;                 // the phase
    logic [4:0]               ss;                 // the solve's step
    logic [TB-1:0]            tl;                 // T, p and T C, latched at go_a
    logic [OB-1:0]            pl;
    logic [VB-1:0]            nv;
    logic [W_U-1:0]           u0, u1, u2;
    logic [CB-1:0]            wc;                 // the channel being solved or weighted
    logic signed [W_RP-1:0]   rp0, rp1, rp2;
    logic signed [W_MP:0]     t0, t1, t2, n1, n2, del, aa11, aa12, aa22;
    logic signed [W_A-1:0]    a1, a2;
    logic signed [W_G-1:0]    g01, g02, g10, g11, g20;
    logic signed [W_MP+2:0]   eacc;
    logic signed [W_ENT-1:0]  tab [0:C*NE-1];     // each channel's band entries, G or w G
    logic [W_E-1:0]           en [0:C-1];         // E_c
    logic [W_E-1:0]           emin;
    logic [QWT:0]             wt [0:C-1];         // w_c
    logic [OB:0]              wl, wm;             // the weighting's entry
    // the multiplier: |a| times |b|, a 17-bit limb of |b| a clock, the most significant first
    logic                     mu_on, mu_rdy, mu_neg;
    logic [W_RP-1:0]          mu_a;
    logic [17*NLB-1:0]        mu_b;
    logic [3:0]               mu_k;
    logic [W_MP-1:0]          mu_p;
    wire signed [W_MP:0]      mu_res = mu_neg ? -$signed({1'b0, mu_p}) : $signed({1'b0, mu_p});
    // the divider: a quotient bit a clock, the rounding where its result is taken
    logic                     zon, zfin, zneg;
    logic [W_DVD-1:0]         zx;
    logic [W_DVS-1:0]         zd, zr;
    logic [QL-1:0]            zq;
    logic [5:0]               zi;
    // the pass: D requested, D received, the value being made; its products; Y and its peak
    logic [VB:0]              nr, nd, no, ny;
    logic [TB-1:0]            oi;
    logic [CB-1:0]            oc;
    logic                     mi_on, mi_first, mo_busy;
    logic [TB+1:0]            mi_j, mi_jhi;
    logic [VB+1:0]            mi_g;
    logic signed [W_D-1:0]    dbw [0:7];          // D by its index modulo 8: 2L + 4 values at most are live
    logic                     m0_v, m0_f, m0_l, m1_v, m1_f, m1_l, m2_v, m2_f, m2_l;
    logic signed [W_D-1:0]    m0_d;
    logic signed [W_ENT-1:0]  m0_e;
    logic signed [W_D+W_ENT-1:0] m1_p, m2_p;
    logic signed [W_Y-1:0]    yacc, yh;
    logic                     yh_v;
    logic [W_PK-1:0]          wpk;

    assign d_req = ((ph == P_A) || (ph == P_B)) && (nr < {1'b0, nv}) && ({1'b0, nr} <= {1'b0, no} + L + 3);

    always @(posedge clk) begin : whiten
        logic                    mgo, mtake, zgo, ztake, chk, start_a, ydone, valid_e;
        logic signed [W_OP-1:0]  ma, mb, ra;
        logic [W_OP-1:0]         am, bm;
        logic [3:0]              mn;
        logic [W_DVD-1:0]        znum;
        logic [W_DVS-1:0]        zden;
        logic [5:0]              zqb;
        logic                    zsg;
        logic [W_DVS:0]          zt, zt2, zw;
        logic [QL:0]             zres;
        logic signed [W_MP:0]    dl, nn2, mg2, nm;
        logic signed [W_A-1:0]   s12, d12;
        logic signed [W_G-1:0]   ga1, ga2, gb01, gb02, gb10, gb11, gb20;
        logic signed [W_RL-1:0]  q0, q1, q2;
        logic [W_U-1:0]          tt;
        logic [TB+1:0]           jlo, jhi, ll, mm, ii, jj, tm;
        logic [VB+1:0]           hi_g;
        logic signed [W_Y-1:0]   yn;
        logic [W_PK-1:0]         ay, pkn;
        logic [W_E-1:0]          em;
        logic [WORD-1:0]         zw32;

        refuse <= 1'b0;
        zero   <= 1'b0;
        a_done <= 1'b0;
        if (rst) begin
            ph <= P_IDLE; ss <= S_RP0; tl <= '0; pl <= '0; nv <= '0; u0 <= '0; u1 <= '0; u2 <= '0; wc <= '0;
            rp0 <= '0; rp1 <= '0; rp2 <= '0; t0 <= '0; t1 <= '0; t2 <= '0; n1 <= '0; n2 <= '0; del <= '0;
            aa11 <= '0; aa12 <= '0; aa22 <= '0; a1 <= '0; a2 <= '0;
            g01 <= '0; g02 <= '0; g10 <= '0; g11 <= '0; g20 <= '0; eacc <= '0; emin <= '0; wl <= '0; wm <= '0;
            for (int i = 0; i < C * NE; i++) tab[i] <= '0;
            for (int i = 0; i < C; i++) begin en[i] <= '0; wt[i] <= '0; end
            mu_on <= 1'b0; mu_rdy <= 1'b0; mu_neg <= 1'b0; mu_a <= '0; mu_b <= '0; mu_k <= '0; mu_p <= '0;
            zon <= 1'b0; zfin <= 1'b0; zneg <= 1'b0; zx <= '0; zd <= '0; zr <= '0; zq <= '0; zi <= '0;
            nr <= '0; nd <= '0; no <= '0; ny <= '0; oi <= '0; oc <= '0;
            mi_on <= 1'b0; mi_first <= 1'b0; mo_busy <= 1'b0; mi_j <= '0; mi_jhi <= '0; mi_g <= '0;
            for (int i = 0; i < 8; i++) dbw[i] <= '0;
            m0_v <= 1'b0; m0_f <= 1'b0; m0_l <= 1'b0; m1_v <= 1'b0; m1_f <= 1'b0; m1_l <= 1'b0;
            m2_v <= 1'b0; m2_f <= 1'b0; m2_l <= 1'b0; m0_d <= '0; m0_e <= '0; m1_p <= '0; m2_p <= '0;
            yacc <= '0; yh <= '0; yh_v <= 1'b0; wpk <= '0; w_v <= 1'b0; w_word <= '0;
        end else begin
            mgo = 1'b0; mtake = 1'b0; zgo = 1'b0; ztake = 1'b0; start_a = 1'b0; chk = 1'b0; valid_e = 1'b0;
            ma = '0; mb = '0; mn = 4'd1; znum = '0; zden = '0; zqb = '0; zsg = 1'b0;
            q0 = q_in[(0 * C + wc) * W_RL +: W_RL];
            q1 = q_in[(((L >= 1) ? 1 : 0) * C + wc) * W_RL +: W_RL];
            q2 = q_in[(((L >= 2) ? 2 : 0) * C + wc) * W_RL +: W_RL];
            // the divider's result as taken: one more when twice the remainder passes the divisor, or equals it
            // with the quotient odd (half to even on the magnitude)
            zw   = {zr, 1'b0};
            zres = {1'b0, zq} + (((zw > {1'b0, zd}) || ((zw == {1'b0, zd}) && zq[0])) ? 1 : 0);

            // ---- the start: T, p, T C and the scales u_l latched ----
            if (go_a) begin
                tt = t_in;
                tl <= t_in;
                pl <= p_in;
                nv <= t_in * C;
                if (p_in == 1) begin
                    u0 <= tt - 1'b1;
                    u1 <= tt;
                    u2 <= '0;
                end else begin
                    u0 <= (tt - 1'b1) * (tt - 2'd2);
                    u1 <= tt * (tt - 2'd2);
                    u2 <= tt * (tt - 1'b1);
                end
                wc <= '0;
                ss <= S_RP0;
                ph <= P_LAG;
            end
            if ((ph == P_LAG) && !lag_busy) ph <= P_SOLVE;

            // ---- the solve, a step at a time ----
            if (ph == P_SOLVE) begin
                case (ss)
                    S_RP0: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = q0; mb = u0; mn = 4'd1; end
                        if (mu_rdy) begin mtake = 1'b1; rp0 <= mu_res[W_RP-1:0]; ss <= S_RP1; end
                    end
                    S_RP1: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = q1; mb = u1; mn = 4'd1; end
                        if (mu_rdy) begin
                            mtake = 1'b1;
                            rp1 <= mu_res[W_RP-1:0];
                            rp2 <= '0;
                            ss <= (pl == 2) ? S_RP2 : S_CHK;
                        end
                    end
                    S_RP2: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = q2; mb = u2; mn = 4'd1; end
                        if (mu_rdy) begin mtake = 1'b1; rp2 <= mu_res[W_RP-1:0]; ss <= S_SQ0; end
                    end
                    S_SQ0: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = rp0; mb = rp0; mn = NLB; end
                        if (mu_rdy) begin mtake = 1'b1; t0 <= mu_res; ss <= S_SQ1; end
                    end
                    S_SQ1: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = rp1; mb = rp1; mn = NLB; end
                        if (mu_rdy) begin mtake = 1'b1; t1 <= mu_res; ss <= S_R02; end
                    end
                    S_R02: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = rp0; mb = rp2; mn = NLB; end
                        if (mu_rdy) begin mtake = 1'b1; t2 <= mu_res; ss <= S_N1; end
                    end
                    S_N1: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = rp0 - rp2; mb = rp1; mn = NLB; end
                        if (mu_rdy) begin mtake = 1'b1; n1 <= mu_res; ss <= S_CHK; end
                    end
                    S_CHK: begin
                        // THE POSITIVE-DEFINITE CHECK: Levinson's E > 0 and |k| < 1 at each step
                        if (pl == 1) begin
                            ra  = rp1;
                            if (ra < 0) ra = -ra;
                            chk = (ra < rp0);
                        end else begin
                            dl  = t0 - t1;
                            nn2 = t2 - t1;
                            mg2 = (nn2 < 0) ? -nn2 : nn2;
                            chk = (dl > 0) && (mg2 < dl);
                            del <= dl;
                            n2  <= nn2;
                        end
                        if (chk) ss <= S_DA1;
                        else begin refuse <= 1'b1; ph <= P_IDLE; end
                    end
                    S_DA1: begin
                        if (!zon && !zfin) begin
                            zgo = 1'b1;
                            zqb = QL;
                            if (pl == 1) begin
                                ra   = rp1;
                                zsg  = (ra < 0);
                                if (ra < 0) ra = -ra;
                                am   = ra;
                                znum = {am, {F{1'b0}}};
                                zden = rp0;
                            end else begin
                                nm   = n1;
                                zsg  = (nm < 0);
                                if (nm < 0) nm = -nm;
                                znum = {nm, {F{1'b0}}};
                                zden = del;
                            end
                        end
                        if (zfin) begin
                            ztake = 1'b1;
                            a1 <= zneg ? -$signed({1'b0, zres}) : $signed({1'b0, zres});
                            a2 <= '0;
                            ss <= (pl == 2) ? S_DA2 : S_TRI;
                        end
                    end
                    S_DA2: begin
                        if (!zon && !zfin) begin
                            zgo  = 1'b1;
                            zqb  = QL;
                            nm   = n2;
                            zsg  = (nm < 0);
                            if (nm < 0) nm = -nm;
                            znum = {nm, {F{1'b0}}};
                            zden = del;
                        end
                        if (zfin) begin
                            ztake = 1'b1;
                            a2 <= zneg ? -$signed({1'b0, zres}) : $signed({1'b0, zres});
                            ss <= S_TRI;
                        end
                    end
                    S_TRI: begin
                        // THE TRIANGLE: the rounded law is stationary
                        s12 = a1 + a2;
                        d12 = a2 - a1;
                        if ((a2 < ONE_A) && (a2 > -ONE_A) && (s12 < ONE_A) && (d12 < ONE_A)) ss <= S_AA11;
                        else begin refuse <= 1'b1; ph <= P_IDLE; end
                    end
                    S_AA11: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = a1; mb = a1; mn = 4'd2; end
                        if (mu_rdy) begin mtake = 1'b1; aa11 <= mu_res; aa12 <= '0; aa22 <= '0; ss <= (pl == 2) ? S_AA12 : S_G; end
                    end
                    S_AA12: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = a1; mb = a2; mn = 4'd2; end
                        if (mu_rdy) begin mtake = 1'b1; aa12 <= mu_res; ss <= S_AA22; end
                    end
                    S_AA22: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = a2; mb = a2; mn = 4'd2; end
                        if (mu_rdy) begin mtake = 1'b1; aa22 <= mu_res; ss <= S_G; end
                    end
                    S_G: begin
                        // the band's entries: G(0,0) = 2^2F, G(0,1), G(0,2), G(1,0), G(1,1), G(2,0)
                        ga1  = a1;
                        ga2  = a2;
                        gb01 = ONE_G + aa11;
                        gb02 = ONE_G + aa11 + aa22;
                        gb10 = -(ga1 <<< F);
                        gb11 = -(ga1 <<< F) + aa12;
                        gb20 = -(ga2 <<< F);
                        g01 <= gb01; g02 <= gb02; g10 <= gb10; g11 <= gb11; g20 <= gb20;
                        tab[wc * NE + 0]       <= ONE_G;
                        tab[wc * NE + 1]       <= gb01;
                        tab[wc * NE + LP1]     <= gb10;
                        if (L >= 2) begin
                            tab[wc * NE + 2]       <= gb02;
                            tab[wc * NE + LP1 + 1] <= gb11;
                            tab[wc * NE + 2 * LP1] <= gb20;
                        end
                        ss <= (C > 1) ? S_E0 : S_NEXT;
                    end
                    S_E0: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = rp0; mb = (pl == 2) ? g02 : g01; mn = 4'd3; end
                        if (mu_rdy) begin mtake = 1'b1; eacc <= mu_res; ss <= S_E1; end
                    end
                    S_E1: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = rp1; mb = (pl == 2) ? g11 : g10; mn = 4'd3; end
                        if (mu_rdy) begin mtake = 1'b1; eacc <= eacc + (mu_res <<< 1); ss <= (pl == 2) ? S_E2 : S_EST; end
                    end
                    S_E2: begin
                        if (!mu_on && !mu_rdy) begin mgo = 1'b1; ma = rp2; mb = g20; mn = 4'd3; end
                        if (mu_rdy) begin mtake = 1'b1; eacc <= eacc + (mu_res <<< 1); ss <= S_EST; end
                    end
                    S_EST: begin
                        en[wc] <= eacc[W_E-1:0];
                        ss <= S_NEXT;
                    end
                    S_NEXT: begin
                        if (wc == C - 1) begin
                            wc <= '0;
                            if (C > 1) ss <= S_EMIN;
                            else start_a = 1'b1;
                        end else begin
                            wc <= wc + 1'b1;
                            ss <= S_RP0;
                        end
                    end
                    S_EMIN: begin
                        em = en[0];
                        for (int c = 1; c < C; c++) if (en[c] < em) em = en[c];
                        emin <= em;
                        ss <= S_W;
                    end
                    S_W: begin
                        if (!zon && !zfin) begin
                            zgo  = 1'b1;
                            zqb  = QWT;
                            znum = {emin, {F{1'b0}}};
                            zden = en[wc];
                            zsg  = 1'b0;
                        end
                        if (zfin) begin
                            ztake = 1'b1;
                            wt[wc] <= zres[QWT:0];
                            wl <= '0;
                            wm <= '0;
                            ss <= S_WG;
                        end
                    end
                    S_WG: begin
                        // each entry of the channel becomes w_c G
                        valid_e = ((wl + wm) <= pl);
                        if (valid_e && !mu_on && !mu_rdy) begin
                            mgo = 1'b1; ma = tab[wc * NE + wl * LP1 + wm]; mb = wt[wc]; mn = 4'd2;
                        end
                        if (!valid_e || mu_rdy) begin
                            if (mu_rdy) begin
                                mtake = 1'b1;
                                tab[wc * NE + wl * LP1 + wm] <= mu_res[W_ENT-1:0];
                            end
                            if (wm == L) begin
                                wm <= '0;
                                if (wl == L) begin
                                    if (wc == C - 1) start_a = 1'b1;
                                    else begin wc <= wc + 1'b1; ss <= S_W; end
                                end else begin
                                    wl <= wl + 1'b1;
                                end
                            end else begin
                                wm <= wm + 1'b1;
                            end
                        end
                    end
                    default: ;
                endcase
            end
            if (start_a) begin
                ph <= P_A;
                nr <= '0; nd <= '0; no <= '0; ny <= '0; oi <= '0; oc <= '0;
                mi_on <= 1'b0; mo_busy <= 1'b0; yh_v <= 1'b0; wpk <= '0;
            end
            if (go_b) begin
                ph <= P_B;
                nr <= '0; nd <= '0; no <= '0; ny <= '0; oi <= '0; oc <= '0;
                mi_on <= 1'b0; mo_busy <= 1'b0; yh_v <= 1'b0;
            end

            // ---- the multiplier ----
            if (mtake) mu_rdy <= 1'b0;
            if (mgo) begin
                am = (ma < 0) ? -ma : ma;
                bm = (mb < 0) ? -mb : mb;
                mu_a   <= am[W_RP-1:0];
                mu_b   <= bm;
                mu_neg <= (ma < 0) != (mb < 0);
                mu_k   <= mn - 1'b1;
                mu_p   <= '0;
                mu_on  <= 1'b1;
            end else if (mu_on) begin
                mu_p <= (mu_p << 17) + mu_a * mu_b[mu_k * 17 +: 17];
                mu_k <= mu_k - 1'b1;
                if (mu_k == 0) begin
                    mu_on  <= 1'b0;
                    mu_rdy <= 1'b1;
                end
            end

            // ---- the pass: D requested and received ----
            if (d_req) nr <= nr + 1'b1;
            if (d_v && ((ph == P_A) || (ph == P_B))) begin
                dbw[nd[2:0]] <= d_val;
                nd <= nd + 1'b1;
            end
            // a value is begun when the D it reads has come, in pass B only when the divider's hold is free
            ii   = oi;
            jlo  = (ii > pl) ? ii - pl : '0;
            jhi  = ((ii + pl) < tl) ? ii + pl : tl - 1'b1;
            hi_g = no - ii + jhi;
            if (!mi_on && ((ph == P_A) || (ph == P_B)) && (no < {1'b0, nv}) && (nd > hi_g)
                    && ((ph == P_A) || (!yh_v && !mo_busy))) begin
                mi_on    <= 1'b1;
                mi_first <= 1'b1;
                mo_busy  <= 1'b1;
                mi_j     <= jlo;
                mi_jhi   <= jhi;
                mi_g     <= no - ii + jlo;
            end
            // a product a clock: D[j] and the entry G(|i-j|, M)
            m0_v <= 1'b0;
            if (mi_on) begin
                jj = mi_j;
                tm = tl - 1'b1;
                ll = (ii > jj) ? ii - jj : jj - ii;
                mm = (ii < jj) ? ii : jj;
                if (tm - ii < mm) mm = tm - ii;
                if (tm - jj < mm) mm = tm - jj;
                if (pl - ll < mm) mm = pl - ll;
                m0_v     <= 1'b1;
                m0_d     <= dbw[mi_g[2:0]];
                m0_e     <= tab[oc * NE + ll * LP1 + mm];
                m0_f     <= mi_first;
                m0_l     <= (mi_j == mi_jhi);
                mi_first <= 1'b0;
                mi_j     <= mi_j + 1'b1;
                mi_g     <= mi_g + 1'b1;
                if (mi_j == mi_jhi) begin
                    mi_on <= 1'b0;
                    no    <= no + 1'b1;
                    if (oi == tl - 1'b1) begin
                        oi <= '0;
                        oc <= oc + 1'b1;
                    end else begin
                        oi <= oi + 1'b1;
                    end
                end
            end
            m1_v <= m0_v; m1_f <= m0_f; m1_l <= m0_l; m1_p <= m0_d * m0_e;
            m2_v <= m1_v; m2_f <= m1_f; m2_l <= m1_l; m2_p <= m1_p;
            ydone = 1'b0;
            yn    = '0;
            if (m2_v) begin
                yn = m2_p;
                if (!m2_f) yn = yacc + m2_p;
                yacc  <= yn;
                ydone = m2_l;
            end
            if (ydone) begin
                mo_busy <= 1'b0;
                ay = yn[W_Y-1] ? -yn : yn;
                if (ph == P_A) begin
                    pkn = (ay > wpk) ? ay : wpk;
                    wpk <= pkn;
                    ny  <= ny + 1'b1;
                    if (ny + 1'b1 == {1'b0, nv}) begin
                        if (pkn == '0) begin zero <= 1'b1; ph <= P_IDLE; end
                        else begin a_done <= 1'b1; ph <= P_WB; end
                    end
                end else begin
                    yh   <= yn;
                    yh_v <= 1'b1;
                end
            end

            // ---- pass B: |Y| COEFF_MAX / peak, then the rounding and the sign, offered to the engine ----
            if (ph == P_B) begin
                if (yh_v && !zon && !zfin) begin
                    ay   = yh[W_Y-1] ? -yh : yh;
                    zgo  = 1'b1;
                    zqb  = QP;
                    znum = ay * QMAX;
                    zden = wpk;
                    zsg  = yh[W_Y-1];
                    yh_v <= 1'b0;
                end
                if (zfin && !w_v) begin
                    ztake  = 1'b1;
                    zw32   = zres;
                    w_word <= zneg ? -zw32 : zw32;
                    w_v    <= 1'b1;
                end
                if (w_take) begin
                    w_v <= 1'b0;
                    ny  <= ny + 1'b1;
                    if (ny + 1'b1 == {1'b0, nv}) ph <= P_IDLE;
                end
            end

            // ---- the divider ----
            if (ztake) zfin <= 1'b0;
            if (zgo) begin
                zx   <= znum;
                zd   <= zden;
                zr   <= znum >> zqb;
                zq   <= '0;
                zi   <= zqb;
                zneg <= zsg;
                zon  <= 1'b1;
            end else if (zon) begin
                zt = {zr, zx[zi - 1'b1]};
                if (zt >= {1'b0, zd}) begin
                    zt2 = zt - {1'b0, zd};
                    zr <= zt2[W_DVS-1:0];
                    zq <= {zq[QL-2:0], 1'b1};
                end else begin
                    zr <= zt[W_DVS-1:0];
                    zq <= {zq[QL-2:0], 1'b0};
                end
                zi <= zi - 1'b1;
                if (zi == 6'd1) begin
                    zon  <= 1'b0;
                    zfin <= 1'b1;
                end
            end
        end
    end
endmodule

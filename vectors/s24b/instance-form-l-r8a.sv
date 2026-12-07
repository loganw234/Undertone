// Written by hand by parcel S24B on 2026-12-07, in the form of the IP instance wrapper that v++ 2022.2 generated in
// round 8's link l-r8a (<repos>/AOTPU/Data/runs/2026-12-02-r8/box/box-back-r8/l-r8a/out/_x_hw/link/vivado/vpl/prj/
// prj.gen/my_rm/bd/ulp/ip/ulp_undertone_krnl_1_0/synth/ulp_undertone_krnl_1_0.sv, lines 235 to 251, read that day).
// None of that generated file is copied: its parameter list is the top's eleven parameters with the values round 8's
// packaging printed (its package.log, lines 122 to 132), and its ports are cut to two. A known answer for
// hw/manifest.py's instance_params, worked by hand: SAMPLE_BITS=16 CHANNELS=1 B_FILTERS=4 B_TAPS=128 B_ROWS=4
// B_POOL=65536 B_SCORE_SHIFT=31 B_HIDDEN=12 B_HIDDEN_SHIFT=31 RECORD_QUEUE=512 REPLAY_QUEUE=64.
module ulp_undertone_krnl_1_0 (
  ap_clk,
  ap_rst_n
);

input wire ap_clk;
input wire ap_rst_n;

(* SDX_KERNEL = "true" *)
(* SDX_KERNEL_TYPE = "rtl" *)
(* SDX_KERNEL_SYNTH_INST = "inst" *)
  undertone_krnl #(
    .SAMPLE_BITS(16),
    .CHANNELS(1),
    .B_FILTERS(4),
    .B_TAPS(128),
    .B_ROWS(4),
    .B_POOL(65536),
    .B_SCORE_SHIFT(31),
    .B_HIDDEN(12),
    .B_HIDDEN_SHIFT(31),
    .RECORD_QUEUE(512),
    .REPLAY_QUEUE(64)
  ) inst (
    .ap_clk(ap_clk),
    .ap_rst_n(ap_rst_n)
  );
endmodule

`default_nettype none
module efpga_lut4 (
    input  logic [3:0]  a,
    input  logic [15:0] truth_table,
    output logic        y
);
    assign y = truth_table[a];
endmodule
`default_nettype wire

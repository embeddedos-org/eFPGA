`default_nettype none
// Educational local tile; NOT an authenticated configuration controller.
module efpga_demo_tile (
    input  logic        clk,
    input  logic        rst_n,
    input  logic        cfg_load,
    input  logic [15:0] cfg_truth_table,
    input  logic        cfg_registered,
    input  logic [3:0]  a,
    output logic        y
);
    logic [15:0] truth_table;
    logic registered_mode, q, comb_y;
    efpga_lut4 u_lut (.a(a), .truth_table(truth_table), .y(comb_y));
    // Synchronous active-low reset. Config has priority and clears old state.
    always_ff @(posedge clk) begin
        if (!rst_n) begin
            truth_table     <= 16'h0000;
            registered_mode <= 1'b0;
            q               <= 1'b0;
        end else if (cfg_load) begin
            truth_table     <= cfg_truth_table;
            registered_mode <= cfg_registered;
            q               <= 1'b0;
        end else begin
            q <= comb_y;
        end
    end
    assign y = registered_mode ? q : comb_y;
endmodule
`default_nettype wire

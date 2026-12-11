`timescale 1ns/1ps
`default_nettype none
module tb_demo_tile;
    logic clk=0, rst_n=0, cfg_load=0, cfg_registered=0;
    logic [15:0] cfg_truth_table=0;
    logic [3:0] a=0;
    logic y;
    always #5 clk=~clk;
    efpga_demo_tile dut (.*);
    task automatic tick;
        @(posedge clk); #1;
    endtask
    initial begin
        tick();
        if (y !== 1'b0) $fatal(1,"reset failed");
        @(negedge clk); rst_n=1; cfg_load=1; cfg_truth_table=16'h6996;
        tick();
        @(negedge clk); cfg_load=0;
        for (int i=0;i<16;i++) begin
            a=i[3:0]; #1;
            if (y !== (^a)) $fatal(1,"parity failed at %0d",i);
        end
        @(negedge clk); cfg_load=1; cfg_registered=1; cfg_truth_table=16'hAAAA; a=1;
        tick(); if (y !== 1'b0) $fatal(1,"config must clear q");
        @(negedge clk); cfg_load=0; a=1;
        tick(); if (y !== 1'b1) $fatal(1,"registered capture failed");
        @(negedge clk); a=0; #1;
        if (y !== 1'b1) $fatal(1,"registered hold failed");
        tick(); if (y !== 1'b0) $fatal(1,"registered second capture failed");
        @(negedge clk); rst_n=0; tick();
        if (y !== 1'b0) $fatal(1,"second reset failed");
        $display("PASS: LUT4 demo tile"); $finish;
    end
endmodule
`default_nettype wire

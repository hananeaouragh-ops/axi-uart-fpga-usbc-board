// Simulation only. Immediate SystemVerilog assertions with previous-cycle state.
reg wait_r, wait_b;
reg [33:0] prev_r;
reg [1:0] prev_b;
integer r_checks, b_checks;
always @(posedge s_axi_aclk or negedge s_axi_aresetn) begin
    if (!s_axi_aresetn) begin
        wait_r <= 0;
        wait_b <= 0;
        r_checks <= 0;
        b_checks <= 0;
    end else begin
        if (wait_r) begin
            assert (s_axi_rvalid && {s_axi_rdata,s_axi_rresp} == prev_r)
              else $fatal(1,"AXI_R_HOLD failed");
            r_checks <= r_checks + 1;
        end
        if (wait_b) begin
            assert (s_axi_bvalid && s_axi_bresp == prev_b)
              else $fatal(1,"AXI_B_HOLD failed");
            b_checks <= b_checks + 1;
        end
        wait_r <= s_axi_rvalid && !s_axi_rready;
        wait_b <= s_axi_bvalid && !s_axi_bready;
        prev_r <= {s_axi_rdata,s_axi_rresp};
        prev_b <= s_axi_bresp;
    end
end

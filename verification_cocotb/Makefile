COMPILE_ARGS += -DUART_CHECKS -I$(CURDIR)
CUSTOM_COMPILE_DEPS += $(CURDIR)/checks.svh
SIM ?= icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(wildcard $(CURDIR)/rtl/*.v)
COCOTB_TOPLEVEL = axi_uart_top
COCOTB_TEST_MODULES = test_uart
include $(shell cocotb-config --makefiles)/Makefile.sim

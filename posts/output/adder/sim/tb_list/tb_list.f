#=========================================================
# File list for simulation
# Auto-generated
#=========================================================

# UVM
+incdir+$UVM_HOME/src

#=========================================================
# Agent Packages (each pkg includes all agent files)
#=========================================================
+incdir+../adder_agent
../adder_agent/adder_if.sv
../adder_agent/adder_pkg.sv

#=========================================================
# ENV
#=========================================================

+incdir+../env
../env/env_pkg.sv

+incdir+../snr/sequence
../snr/sequence/seq_pkg.sv

+incdir+../snr/testcase
../snr/testcase/test_pkg.sv

// #=========================================================
// # TB TOP
// #=========================================================
+incdir+../tb_top

../tb_top/tb_top.sv
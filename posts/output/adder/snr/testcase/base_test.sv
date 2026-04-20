class base_test extends uvm_test;

    `uvm_component_utils(base_test)

    //----------------------------------------------------------------------
    // Components
    //----------------------------------------------------------------------
    adder_env env;

    //----------------------------------------------------------------------
    // Sequences (one per agent)
    //----------------------------------------------------------------------
    adder_base_seq adder_seq;

    //----------------------------------------------------------------------
    // Constructor
    //----------------------------------------------------------------------
    function new(string name = "base_test", uvm_component parent);
        super.new(name, parent);
    endfunction

    //----------------------------------------------------------------------
    // Build Phase
    //----------------------------------------------------------------------
    function void build_phase(uvm_phase phase);
        super.build_phase(phase);

        env = adder_env::type_id::create("env", this);
    endfunction

    //----------------------------------------------------------------------
    // Run Phase
    //----------------------------------------------------------------------
    task run_phase(uvm_phase phase);
        super.run_phase(phase);

        phase.raise_objection(this);

        //------------------------------------------------------------------
        // Create sequences
        //------------------------------------------------------------------
        adder_seq = adder_base_seq::type_id::create("adder_seq");

        //------------------------------------------------------------------
        // Start sequences (parallel)
        //------------------------------------------------------------------
        fork
            adder_seq.start(env.adder_agt.sqr);
        join

        phase.drop_objection(this);
    endtask

endclass
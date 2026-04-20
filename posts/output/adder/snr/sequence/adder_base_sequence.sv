class adder_base_seq extends uvm_sequence#(adder_seq_item);

    `uvm_object_utils(adder_base_seq)

    //----------------------------------------------------------------------
    // Rand variables (only for input ports)
    //----------------------------------------------------------------------
    rand bit [31:0] a;
    rand bit [31:0] b;

    function new(string name = "adder_base_seq");
        super.new(name);
    endfunction

    task body();
        adder_seq_item item;

        item = adder_seq_item::type_id::create("item");

        start_item(item);
            item.randomize() with {
                a == local::a;
                b == local::b;
            };
        finish_item(item);

    endtask

endclass
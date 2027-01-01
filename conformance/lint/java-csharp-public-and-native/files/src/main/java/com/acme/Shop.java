package com.acme;

/** @hih intent: Shop. */
public class Shop {
    /** @hih intent: Opens. */
    @Hih(intent = "Opens.")
    public void open() {}

    public void close() {}

    void restock() {}
}

class Helper {
    public void help() {}
}

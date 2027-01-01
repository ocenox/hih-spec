package de.acme.tariff;

public class Tariff {
    public int level(int revenue) {
        return revenue > 1000 ? 2 : 1;
    }
}

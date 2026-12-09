package dev.mqdk.fixture;

final class ChargeRules {
    static final int MAX = 64;

    private ChargeRules() {}

    static int validate(int value) {
        if (value < 0 || value > MAX) {
            throw new IllegalArgumentException("Charge outside 0.." + MAX + ": " + value);
        }
        return value;
    }
}

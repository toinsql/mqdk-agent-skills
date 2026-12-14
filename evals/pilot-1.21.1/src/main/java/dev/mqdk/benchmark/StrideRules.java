package dev.mqdk.benchmark;

final class StrideRules {
    static final int MAX_RECORDED = 256;

    private StrideRules() {}

    static boolean canStride(boolean mainHand, boolean onGround, boolean inWater, boolean coolingDown) {
        return mainHand && onGround && !inWater && !coolingDown;
    }

    static int recordStride(int uses) {
        return Math.clamp(uses, 0, MAX_RECORDED - 1) + 1;
    }
}

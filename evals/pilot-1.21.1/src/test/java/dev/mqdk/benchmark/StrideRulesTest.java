package dev.mqdk.benchmark;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class StrideRulesTest {
    @Test void onlyGroundedDryMainHandWithNoCooldownCanStride() {
        assertTrue(StrideRules.canStride(true, true, false, false));
        assertFalse(StrideRules.canStride(false, true, false, false));
        assertFalse(StrideRules.canStride(true, false, false, false));
        assertFalse(StrideRules.canStride(true, true, true, false));
        assertFalse(StrideRules.canStride(true, true, false, true));
    }

    @Test void persistentCounterStaysInCodecRange() {
        assertEquals(1, StrideRules.recordStride(0));
        assertEquals(2, StrideRules.recordStride(1));
        assertEquals(256, StrideRules.recordStride(255));
        assertEquals(256, StrideRules.recordStride(256));
        assertEquals(256, StrideRules.recordStride(Integer.MAX_VALUE));
    }
}

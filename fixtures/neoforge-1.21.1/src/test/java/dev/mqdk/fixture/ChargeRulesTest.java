package dev.mqdk.fixture;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ChargeRulesTest {
    @ParameterizedTest
    @ValueSource(ints = {0, 17, 64})
    void retainsAllowedCharges(int charge) {
        assertEquals(charge, ChargeRules.validate(charge));
    }

    @ParameterizedTest
    @ValueSource(ints = {Integer.MIN_VALUE, -1, 65, Integer.MAX_VALUE})
    void rejectsInvalidWireCharges(int charge) {
        assertThrows(IllegalArgumentException.class, () -> ChargeRules.validate(charge));
    }
}

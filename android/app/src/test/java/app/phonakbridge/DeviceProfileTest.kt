package app.phonakbridge

import org.junit.Assert.*
import org.junit.Test

class DeviceProfileTest {
    @Test fun selectsOnlyKnownDisModelCodes() {
        assertEquals("067-1570", DeviceProfile.parseModelCode("Phonak Terra+ 067-1570"))
        assertSame(DeviceProfile.TERRA, DeviceProfile.forModelCode("067-1570"))
        assertNull(DeviceProfile.parseModelCode("Audéo Sphere"))
        assertNull(DeviceProfile.parseModelCode(null))
        assertNull(DeviceProfile.parseModelCode("1067-15701"))
        assertSame(DeviceProfile.DEFAULT, DeviceProfile.forModelCode("067-9999"))
        assertSame(DeviceProfile.DEFAULT, DeviceProfile.forModelCode(null))
    }

    @Test fun defaultKeepsOriginalProtocolSettings() {
        val profile = DeviceProfile.DEFAULT
        assertEquals(Protocol.SUBSCRIBED_PARAMS, profile.subscription)
        assertEquals(ReadStrategy.INDIVIDUAL, profile.readStrategy)
        assertEquals(ProgramFormat.STANDARD, profile.programFormat)
        assertFalse(profile.renewBeforeChanges)
        assertFalse(profile.verifyChanges)
        assertNull(profile.supportedActions)
    }

    @Test fun terraUsesItsOwnSessionSettings() {
        val profile = DeviceProfile.TERRA
        assertEquals(ReadStrategy.GROUPED, profile.readStrategy)
        assertEquals(ProgramFormat.COMPACT_SLOT, profile.programFormat)
        assertEquals(listOf(Protocol.PARAM_CHANGE_COUNTER, Protocol.PARAM_CHANGE_COUNTER_COMPANION), profile.counterRead)
        assertTrue(profile.renewBeforeChanges)
        assertTrue(profile.verifyChanges)
        assertTrue(profile.skipAutomaticCounter)
    }
}

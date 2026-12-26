package app.phonakbridge

import app.phonakbridge.Protocol as P

enum class ReadStrategy { INDIVIDUAL, GROUPED }
enum class ProgramFormat { STANDARD, COMPACT_SLOT }

/** Protocol differences are selected once when opening a session. */
data class DeviceProfile(
    val id: String,
    val modelCodes: Set<String> = emptySet(),
    val subscription: List<Int> = P.SUBSCRIBED_PARAMS,
    val initialSubscription: List<Int> = emptyList(),
    val initialRead: List<Int> = emptyList(),
    val readStrategy: ReadStrategy = ReadStrategy.INDIVIDUAL,
    val groupedRead: List<Int> = emptyList(),
    val programFormat: ProgramFormat = ProgramFormat.STANDARD,
    val counterRead: List<Int> = listOf(P.PARAM_CHANGE_COUNTER),
    val supportedActions: Set<String>? = null,
    val renewBeforeChanges: Boolean = false,
    val verifyChanges: Boolean = false,
    val skipAutomaticCounter: Boolean = false,
) {
    companion object {
        val DEFAULT = DeviceProfile(id = "default")
        val TERRA = DeviceProfile(
            id = "terra",
            modelCodes = setOf("067-1570"),
            initialSubscription = listOf(P.PARAM_CHANGE_COUNTER, P.PARAM_CHANGE_COUNTER_COMPANION),
            initialRead = listOf(P.PARAM_OPEN_READ_24, P.PARAM_CHANGE_COUNTER_COMPANION, P.PARAM_CHANGE_COUNTER),
            subscription = P.TERRA_SUBSCRIBED_PARAMS,
            readStrategy = ReadStrategy.GROUPED,
            groupedRead = P.TERRA_GROUPED_READ_PARAMS,
            programFormat = ProgramFormat.COMPACT_SLOT,
            counterRead = listOf(P.PARAM_CHANGE_COUNTER, P.PARAM_CHANGE_COUNTER_COMPANION),
            supportedActions = setOf("refresh", "volume", "program", "mute"),
            renewBeforeChanges = true,
            verifyChanges = true,
            skipAutomaticCounter = true,
        )

        private val profiles = listOf(TERRA)
        fun forModelCode(code: String?): DeviceProfile =
            profiles.firstOrNull { code in it.modelCodes } ?: DEFAULT

        /** Extract a model code only from the DIS Model Number characteristic. */
        private val modelPattern = Regex("""(?<![A-Za-z0-9])\d{3}-\d{4}(?![A-Za-z0-9])""")
        fun parseModelCode(model: String?): String? = modelPattern.find(model.orEmpty())?.value
    }
}

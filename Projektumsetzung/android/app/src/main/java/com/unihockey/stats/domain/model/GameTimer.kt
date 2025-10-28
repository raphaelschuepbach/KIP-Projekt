package com.unihockey.stats.domain.model

data class GameTimer(
    val totalTime: Int = 0, // Gesamtspielzeit in Sekunden
    val currentTime: Int = 0, // Aktuelle Zeit in Sekunden
    val isRunning: Boolean = false,
    val isPaused: Boolean = false,
    val period: Int = 1, // Aktuelle Periode (1-3)
    val periodTime: Int = 0 // Zeit in aktueller Periode
)

enum class GamePhase {
    PRE_GAME, // Vor dem Spiel
    FIRST_PERIOD, // 1. Drittel
    FIRST_BREAK, // 1. Pause
    SECOND_PERIOD, // 2. Drittel
    SECOND_BREAK, // 2. Pause
    THIRD_PERIOD, // 3. Drittel
    POST_GAME // Nach dem Spiel
}

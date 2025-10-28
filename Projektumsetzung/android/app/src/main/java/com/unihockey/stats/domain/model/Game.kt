package com.unihockey.stats.domain.model

data class Game(
    val id: Int,
    val opponentName: String,
    val gameDate: Long,
    val status: GameStatus,
    val createdAt: Long,
    val finishedAt: Long?
)

enum class GameStatus {
    SETUP, RUNNING, PAUSED, FINISHED
}

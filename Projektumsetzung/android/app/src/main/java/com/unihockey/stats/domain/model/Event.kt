package com.unihockey.stats.domain.model

data class Event(
    val id: Int,
    val gameId: Int,
    val playerId: Int?,
    val lineNumber: Int?,
    val eventType: EventType,
    val gameTime: Int,
    val timestamp: Long,
    val isDeleted: Boolean
)

enum class EventType {
    GOAL, ASSIST, PLUS, MINUS, PENALTY,
    BULLY_WON, BULLY_LOST,
    POWERPLAY_PLUS, POWERPLAY_MINUS,
    BOXPLAY_PLUS, BOXPLAY_MINUS,
    LINE_PLUS, LINE_MINUS
}

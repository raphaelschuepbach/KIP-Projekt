package com.unihockey.stats.domain.model

data class Player(
    val id: Int,
    val name: String,
    val role: PlayerRole
)

enum class PlayerRole {
    GOALKEEPER, FIELD_PLAYER
}

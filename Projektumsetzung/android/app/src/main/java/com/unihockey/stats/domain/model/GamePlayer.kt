package com.unihockey.stats.domain.model

data class GamePlayer(
    val gameId: Int,
    val player: Player,
    val lineNumber: Int?, // 1-3 oder null
    val isActive: Boolean
)

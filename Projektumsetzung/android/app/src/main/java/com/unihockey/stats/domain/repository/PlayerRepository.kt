package com.unihockey.stats.domain.repository

import com.unihockey.stats.domain.model.Player
import kotlinx.coroutines.flow.Flow

interface PlayerRepository {
    fun getAllPlayers(): Flow<List<Player>>
    suspend fun syncPlayers()
}

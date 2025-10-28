package com.unihockey.stats.domain.repository

import com.unihockey.stats.domain.model.Game
import com.unihockey.stats.domain.model.GameStatus
import kotlinx.coroutines.flow.Flow

interface GameRepository {
    suspend fun createGame(opponentName: String, gameDate: Long, playerAssignments: List<Pair<Int, Int?>>): Int
    fun getGame(gameId: Int): Flow<Game?>
    fun getAllGames(): Flow<List<Game>>
    suspend fun updateGameStatus(gameId: Int, status: GameStatus)
}

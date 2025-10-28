package com.unihockey.stats.data.local.dao

import androidx.room.*
import com.unihockey.stats.data.local.entities.GamePlayerEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface GamePlayerDao {
    @Insert
    suspend fun insertGamePlayers(gamePlayers: List<GamePlayerEntity>)
    
    @Query("SELECT * FROM game_players WHERE gameId = :gameId")
    fun getGamePlayers(gameId: Int): Flow<List<GamePlayerEntity>>
    
    @Query("SELECT * FROM game_players WHERE gameId = :gameId AND isActive = 1")
    fun getActiveGamePlayers(gameId: Int): Flow<List<GamePlayerEntity>>
    
    @Update
    suspend fun updateGamePlayer(gamePlayer: GamePlayerEntity)
}

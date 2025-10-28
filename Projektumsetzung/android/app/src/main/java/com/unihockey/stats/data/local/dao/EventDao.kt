package com.unihockey.stats.data.local.dao

import androidx.room.*
import com.unihockey.stats.data.local.entities.EventEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface EventDao {
    @Insert
    suspend fun insertEvent(event: EventEntity): Long
    
    @Query("SELECT * FROM events WHERE gameId = :gameId AND isDeleted = 0 ORDER BY gameTime ASC, timestamp ASC")
    fun getGameEvents(gameId: Int): Flow<List<EventEntity>>
    
    @Query("SELECT * FROM events WHERE gameId = :gameId AND isDeleted = 0 ORDER BY timestamp DESC LIMIT 1")
    suspend fun getLatestEvent(gameId: Int): EventEntity?
    
    @Query("SELECT * FROM events WHERE gameId = :gameId ORDER BY gameTime ASC, timestamp ASC")
    fun getAllGameEvents(gameId: Int): Flow<List<EventEntity>>
    
    @Update
    suspend fun updateEvent(event: EventEntity)
    
    @Query("UPDATE events SET isDeleted = 1 WHERE id = :eventId")
    suspend fun markEventAsDeleted(eventId: Int)
    
    @Query("SELECT * FROM events WHERE syncedToServer = 0")
    suspend fun getUnsyncedEvents(): List<EventEntity>
    
    @Query("UPDATE events SET syncedToServer = 1, serverId = :serverId WHERE id = :eventId")
    suspend fun markEventAsSynced(eventId: Int, serverId: Int)
}

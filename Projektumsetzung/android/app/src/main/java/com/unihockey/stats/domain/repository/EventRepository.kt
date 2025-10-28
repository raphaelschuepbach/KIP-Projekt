package com.unihockey.stats.domain.repository

import com.unihockey.stats.domain.model.Event
import kotlinx.coroutines.flow.Flow

interface EventRepository {
    suspend fun createEvent(event: Event)
    fun getGameEvents(gameId: Int): Flow<List<Event>>
    suspend fun undoLatestEvent(gameId: Int): Boolean
}

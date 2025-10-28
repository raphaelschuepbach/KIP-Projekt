package com.unihockey.stats.data.repository

import com.unihockey.stats.data.local.dao.EventDao
import com.unihockey.stats.data.local.entities.EventEntity
import com.unihockey.stats.domain.model.Event
import com.unihockey.stats.domain.model.EventType
import com.unihockey.stats.domain.repository.EventRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject

class EventRepositoryImpl @Inject constructor(
    private val eventDao: EventDao
) : EventRepository {

    override suspend fun createEvent(event: Event) {
        val eventEntity = EventEntity(
            gameId = event.gameId,
            playerId = event.playerId,
            lineNumber = event.lineNumber,
            eventType = event.eventType.name.lowercase(),
            gameTime = event.gameTime,
            timestamp = event.timestamp,
            isDeleted = event.isDeleted
        )
        eventDao.insertEvent(eventEntity)
    }

    override fun getGameEvents(gameId: Int): Flow<List<Event>> {
        return eventDao.getGameEvents(gameId).map { entities ->
            entities.map { it.toDomain() }
        }
    }

    override suspend fun undoLatestEvent(gameId: Int): Boolean {
        val latestEvent = eventDao.getLatestEvent(gameId)
        return if (latestEvent != null) {
            eventDao.markEventAsDeleted(latestEvent.id)
            true
        } else {
            false
        }
    }
}

private fun EventEntity.toDomain(): Event {
    return Event(
        id = id,
        gameId = gameId,
        playerId = playerId,
        lineNumber = lineNumber,
        eventType = when (eventType) {
            "goal" -> EventType.GOAL
            "assist" -> EventType.ASSIST
            "plus" -> EventType.PLUS
            "minus" -> EventType.MINUS
            "penalty" -> EventType.PENALTY
            "bully_won" -> EventType.BULLY_WON
            "bully_lost" -> EventType.BULLY_LOST
            "powerplay_plus" -> EventType.POWERPLAY_PLUS
            "powerplay_minus" -> EventType.POWERPLAY_MINUS
            "boxplay_plus" -> EventType.BOXPLAY_PLUS
            "boxplay_minus" -> EventType.BOXPLAY_MINUS
            "line_plus" -> EventType.LINE_PLUS
            "line_minus" -> EventType.LINE_MINUS
            else -> EventType.PLUS
        },
        gameTime = gameTime,
        timestamp = timestamp,
        isDeleted = isDeleted
    )
}

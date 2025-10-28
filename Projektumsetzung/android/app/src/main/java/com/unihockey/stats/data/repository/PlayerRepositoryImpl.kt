package com.unihockey.stats.data.repository

import com.unihockey.stats.data.local.dao.PlayerDao
import com.unihockey.stats.data.local.entities.PlayerEntity
import com.unihockey.stats.domain.model.Player
import com.unihockey.stats.domain.model.PlayerRole
import com.unihockey.stats.domain.repository.PlayerRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject

class PlayerRepositoryImpl @Inject constructor(
    private val playerDao: PlayerDao
) : PlayerRepository {

    override fun getAllPlayers(): Flow<List<Player>> {
        return playerDao.getAllPlayers().map { entities ->
            entities.map { it.toDomain() }
        }
    }

    override suspend fun syncPlayers() {
        // Hardcoded-Spieler einfügen (wird später durch API-Call ersetzt)
        val players = listOf(
            PlayerEntity(1, "D.Geissbühler", "field_player", System.currentTimeMillis()),
            PlayerEntity(2, "B.Lüthi", "field_player", System.currentTimeMillis()),
            PlayerEntity(3, "L.Leuenberger", "field_player", System.currentTimeMillis()),
            PlayerEntity(4, "R.Schüpbach", "field_player", System.currentTimeMillis()),
            PlayerEntity(5, "M.Geissbühler", "field_player", System.currentTimeMillis()),
            PlayerEntity(6, "C.Mühle", "field_player", System.currentTimeMillis()),
            PlayerEntity(7, "N.Nyffenegger", "field_player", System.currentTimeMillis()),
            PlayerEntity(8, "M.Nyffeler", "field_player", System.currentTimeMillis()),
            PlayerEntity(9, "R.Moser", "field_player", System.currentTimeMillis()),
            PlayerEntity(10, "T.Loosli", "field_player", System.currentTimeMillis()),
            PlayerEntity(11, "B.Jordi", "goalkeeper", System.currentTimeMillis()),
            PlayerEntity(12, "C.Loosli", "goalkeeper", System.currentTimeMillis())
        )
        playerDao.insertAll(players)
    }
}

private fun PlayerEntity.toDomain(): Player {
    return Player(
        id = id,
        name = name,
        role = when (role) {
            "goalkeeper" -> PlayerRole.GOALKEEPER
            "field_player" -> PlayerRole.FIELD_PLAYER
            else -> PlayerRole.FIELD_PLAYER
        }
    )
}

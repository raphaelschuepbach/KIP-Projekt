package com.unihockey.stats.ui.components

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.unihockey.stats.domain.model.EventType
import com.unihockey.stats.domain.model.Player
import com.unihockey.stats.domain.model.PlayerRole

@Composable
fun PlayerGrid(
    players: List<Player>,
    onEventClick: (Player, EventType) -> Unit,
    modifier: Modifier = Modifier
) {
    val fieldPlayers = players.filter { it.role == PlayerRole.FIELD_PLAYER }
    val goalkeepers = players.filter { it.role == PlayerRole.GOALKEEPER }
    
    LazyVerticalGrid(
        columns = GridCells.Fixed(2),
        modifier = modifier.fillMaxSize(),
        contentPadding = PaddingValues(8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        // Feldspieler
        items(fieldPlayers) { player ->
            PlayerCard(
                player = player,
                onEventClick = onEventClick
            )
        }
        
        // Torhüter
        items(goalkeepers) { player ->
            PlayerCard(
                player = player,
                onEventClick = onEventClick
            )
        }
    }
}

@Composable
private fun PlayerCard(
    player: Player,
    onEventClick: (Player, EventType) -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp)
        ) {
            // Spielername
            Text(
                text = player.name,
                style = MaterialTheme.typography.titleMedium,
                fontWeight = MaterialTheme.typography.titleMedium.fontWeight
            )
            
            Text(
                text = if (player.role == PlayerRole.GOALKEEPER) "Torhüter" else "Feldspieler",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(12.dp))
            
            // Event-Buttons
            if (player.role == PlayerRole.GOALKEEPER) {
                // Torhüter-spezifische Events
                EventButton(
                    eventType = EventType.PLUS,
                    playerName = player.name,
                    lineNumber = null,
                    onClick = { onEventClick(player, EventType.PLUS) }
                )
                
                EventButton(
                    eventType = EventType.MINUS,
                    playerName = player.name,
                    lineNumber = null,
                    onClick = { onEventClick(player, EventType.MINUS) }
                )
            } else {
                // Feldspieler-spezifische Events
                EventButton(
                    eventType = EventType.GOAL,
                    playerName = player.name,
                    lineNumber = 1, // Wird später dynamisch gesetzt
                    onClick = { onEventClick(player, EventType.GOAL) }
                )
                
                EventButton(
                    eventType = EventType.ASSIST,
                    playerName = player.name,
                    lineNumber = 1, // Wird später dynamisch gesetzt
                    onClick = { onEventClick(player, EventType.ASSIST) }
                )
                
                EventButton(
                    eventType = EventType.PLUS,
                    playerName = player.name,
                    lineNumber = 1, // Wird später dynamisch gesetzt
                    onClick = { onEventClick(player, EventType.PLUS) }
                )
                
                EventButton(
                    eventType = EventType.MINUS,
                    playerName = player.name,
                    lineNumber = 1, // Wird später dynamisch gesetzt
                    onClick = { onEventClick(player, EventType.MINUS) }
                )
            }
        }
    }
}

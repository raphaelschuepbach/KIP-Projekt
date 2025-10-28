package com.unihockey.stats.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.unihockey.stats.domain.model.EventType
import com.unihockey.stats.domain.model.Player
import com.unihockey.stats.ui.components.*
import com.unihockey.stats.ui.viewmodel.GamePlayViewModel

@Composable
fun GamePlayScreen(
    gameId: Int,
    viewModel: GamePlayViewModel = hiltViewModel()
) {
    val timer by viewModel.timer.collectAsStateWithLifecycle()
    val players by viewModel.players.collectAsStateWithLifecycle()
    
    LaunchedEffect(gameId) {
        viewModel.loadGame(gameId)
    }
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        // Header
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "Spiel läuft",
                style = MaterialTheme.typography.headlineMedium,
                fontWeight = FontWeight.Bold
            )
            
            Text(
                text = "Spiel ID: $gameId",
                style = MaterialTheme.typography.bodyLarge
            )
        }
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Timer
        TimerDisplay(timer = timer)
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Timer Controls
        TimerControls(
            timer = timer,
            onStart = { viewModel.startTimer() },
            onPause = { viewModel.pauseTimer() },
            onResume = { viewModel.resumeTimer() },
            onStop = { viewModel.stopTimer() },
            onReset = { viewModel.resetTimer() }
        )
        
        Spacer(modifier = Modifier.height(24.dp))
        
        // Event-Erfassung
        Text(
            text = "Event-Erfassung",
            style = MaterialTheme.typography.titleLarge,
            fontWeight = FontWeight.Bold
        )
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Spieler-Grid
        PlayerGrid(
            players = players,
            onEventClick = { player, eventType ->
                viewModel.createEvent(player, eventType)
            }
        )
    }
}
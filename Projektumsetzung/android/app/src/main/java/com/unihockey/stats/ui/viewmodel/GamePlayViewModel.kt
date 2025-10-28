package com.unihockey.stats.ui.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.unihockey.stats.domain.model.Event
import com.unihockey.stats.domain.model.EventType
import com.unihockey.stats.domain.model.GameTimer
import com.unihockey.stats.domain.model.Player
import com.unihockey.stats.domain.repository.EventRepository
import com.unihockey.stats.domain.repository.PlayerRepository
import com.unihockey.stats.domain.repository.TimerRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class GamePlayViewModel @Inject constructor(
    private val playerRepository: PlayerRepository,
    private val eventRepository: EventRepository,
    private val timerRepository: TimerRepository
) : ViewModel() {
    
    private val _players = MutableStateFlow<List<Player>>(emptyList())
    val players: StateFlow<List<Player>> = _players.asStateFlow()
    
    val timer: StateFlow<GameTimer> = timerRepository.getTimer().stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5000),
        initialValue = GameTimer()
    )
    
    private var timerUpdateJob: Job? = null
    
    init {
        loadPlayers()
        startTimerUpdates()
    }
    
    private fun loadPlayers() {
        viewModelScope.launch {
            playerRepository.getAllPlayers().collect { players ->
                _players.value = players
            }
        }
    }
    
    fun loadGame(gameId: Int) {
        // TODO: Game-Details laden
    }
    
    private fun startTimerUpdates() {
        timerUpdateJob = viewModelScope.launch {
            while (true) {
                timerRepository.updateTimer()
                delay(1000) // Update jede Sekunde
            }
        }
    }
    
    fun startTimer() {
        viewModelScope.launch {
            timerRepository.startTimer()
        }
    }
    
    fun pauseTimer() {
        viewModelScope.launch {
            timerRepository.pauseTimer()
        }
    }
    
    fun resumeTimer() {
        viewModelScope.launch {
            timerRepository.resumeTimer()
        }
    }
    
    fun stopTimer() {
        viewModelScope.launch {
            timerRepository.stopTimer()
        }
    }
    
    fun resetTimer() {
        viewModelScope.launch {
            timerRepository.resetTimer()
        }
    }
    
    fun createEvent(player: Player, eventType: EventType) {
        viewModelScope.launch {
            val currentTimer = timer.value
            val event = Event(
                id = 0, // Wird von der Datenbank gesetzt
                gameId = 1, // TODO: Echte Game-ID verwenden
                playerId = player.id,
                lineNumber = null, // TODO: Echte Liniennummer verwenden
                eventType = eventType,
                gameTime = currentTimer.totalTime,
                timestamp = System.currentTimeMillis(),
                isDeleted = false
            )
            
            eventRepository.createEvent(event)
        }
    }
    
    override fun onCleared() {
        super.onCleared()
        timerUpdateJob?.cancel()
    }
}

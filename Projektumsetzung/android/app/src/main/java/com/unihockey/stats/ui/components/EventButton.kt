package com.unihockey.stats.ui.components

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.unihockey.stats.domain.model.EventType

@Composable
fun EventButton(
    eventType: EventType,
    playerName: String,
    lineNumber: Int?,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true
) {
    val buttonColor = when (eventType) {
        EventType.GOAL -> Color(0xFF4CAF50) // Grün
        EventType.ASSIST -> Color(0xFF2196F3) // Blau
        EventType.PLUS -> Color(0xFF8BC34A) // Hellgrün
        EventType.MINUS -> Color(0xFFFF9800) // Orange
        EventType.PENALTY -> Color(0xFFF44336) // Rot
        EventType.BULLY_WON -> Color(0xFF9C27B0) // Lila
        EventType.BULLY_LOST -> Color(0xFF607D8B) // Blaugrau
        EventType.POWERPLAY_PLUS -> Color(0xFF00BCD4) // Cyan
        EventType.POWERPLAY_MINUS -> Color(0xFFFF5722) // Tieforange
        EventType.BOXPLAY_PLUS -> Color(0xFF795548) // Braun
        EventType.BOXPLAY_MINUS -> Color(0xFF9E9E9E) // Grau
        EventType.LINE_PLUS -> Color(0xFF3F51B5) // Indigo
        EventType.LINE_MINUS -> Color(0xFFE91E63) // Pink
    }
    
    val displayText = when (eventType) {
        EventType.GOAL -> "Tor"
        EventType.ASSIST -> "Assist"
        EventType.PLUS -> "+"
        EventType.MINUS -> "-"
        EventType.PENALTY -> "Strafe"
        EventType.BULLY_WON -> "Bully ✓"
        EventType.BULLY_LOST -> "Bully ✗"
        EventType.POWERPLAY_PLUS -> "PP +"
        EventType.POWERPLAY_MINUS -> "PP -"
        EventType.BOXPLAY_PLUS -> "BP +"
        EventType.BOXPLAY_MINUS -> "BP -"
        EventType.LINE_PLUS -> "Linie +"
        EventType.LINE_MINUS -> "Linie -"
    }
    
    val lineText = lineNumber?.let { "Linie $it" } ?: "Torhüter"
    
    Card(
        modifier = modifier
            .fillMaxWidth()
            .padding(4.dp),
        shape = RoundedCornerShape(8.dp),
        colors = CardDefaults.cardColors(
            containerColor = buttonColor.copy(alpha = 0.1f)
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = displayText,
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = buttonColor
            )
            
            Text(
                text = playerName,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface
            )
            
            Text(
                text = lineText,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Button(
                onClick = onClick,
                enabled = enabled,
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(
                    containerColor = buttonColor
                )
            ) {
                Text(
                    text = "Erfassen",
                    color = Color.White,
                    fontWeight = FontWeight.Medium
                )
            }
        }
    }
}

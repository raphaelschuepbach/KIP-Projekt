package com.unihockey.stats

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import com.unihockey.stats.navigation.NavigationHost
import com.unihockey.stats.ui.theme.UnihockeyTheme

@Composable
fun UnihockeyApp() {
    UnihockeyTheme {
        Surface(modifier = Modifier.fillMaxSize()) {
            NavigationHost()
        }
    }
}

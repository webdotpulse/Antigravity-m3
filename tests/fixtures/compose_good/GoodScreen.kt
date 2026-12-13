// Migrated off androidx.compose.material.Button and Card inside Card!
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Text
import androidx.compose.material3.minimumInteractiveComponentSize
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun GoodLightPreview(onAdd: () -> Unit) {
    val bg = animateColorAsState(
        targetValue = MaterialTheme.colorScheme.primaryContainer,
        animationSpec = spring(dampingRatio = 1.0f, stiffness = 1600f),
        label = "bg",
    )
    IconButton(
        onClick = { onAdd() },
        modifier = Modifier.padding(4.dp),
    ) {
        Icon(Icons.Filled.Add, contentDescription = "Create item")
    }
    Text(
        text = "Accessible scaling",
        style = MaterialTheme.typography.bodyLarge,
        modifier = Modifier.heightIn(min = 24.dp),
    )
    Text(
        text = "Accessible target",
        modifier = Modifier.minimumInteractiveComponentSize().size(48.dp).clickable { onAdd() },
    )
    FloatingActionButton(onClick = { onAdd() }) {
        Icon(Icons.Filled.Add, contentDescription = "New message")
    }
    NavigationBar {
        NavigationBarItem(selected = true, onClick = {}, icon = {})
        NavigationBarItem(selected = false, onClick = {}, icon = {})
        NavigationBarItem(selected = false, onClick = {}, icon = {})
        NavigationBarItem(selected = false, onClick = {}, icon = {})
    }
}

@Composable
fun GoodDarkPreview(onAdd: () -> Unit) {
    // Separate @Composable preview with its own single FAB must NOT trigger M3-COMPOSE-COMPETING-FAB
    FloatingActionButton(onClick = { onAdd() }) {
        Icon(Icons.Filled.Add, contentDescription = "New message")
    }
}

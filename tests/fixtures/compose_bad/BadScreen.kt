import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.spring
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.Button
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material3.Card
import androidx.compose.material3.ExtendedFloatingActionButton
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.HorizontalFloatingToolbar
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.wear.compose.material.Chip

@Composable
fun BadRealWorldScreen(onAdd: () -> Unit) {
    val rawColor = Color(0xFF6750A4)
    val ignoredColor = Color(0xFF123456) // m3-audit-ignore: M3-COMPOSE-RAW-COLOR
    val radius = RoundedCornerShape(14.dp)
    val animated = animateColorAsState(
        targetValue = rawColor,
        animationSpec = spring(dampingRatio = Spring.DampingRatioMediumBouncy),
        label = "bg",
    )

    IconButton(
        onClick = { onAdd() },
        modifier = Modifier.padding(4.dp),
    ) {
        Icon(Icons.Filled.Add, contentDescription = null)
    }

    Card(modifier = Modifier.fillMaxWidth()) {
        Column(modifier = Modifier.padding(16.dp)) {
            Card(onClick = { onAdd() }) {
                Text(
                    text = "Fixed height clips at 200%",
                    fontSize = 18.sp,
                    modifier = Modifier.height(20.dp),
                )
            }
        }
    }

    Text(
        text = "Tiny target",
        modifier = Modifier.size(32.dp).clickable { onAdd() },
    )

    SingleChoiceSegmentedButtonRow {}
    FloatingActionButton(onClick = { onAdd() }) {}
    ExtendedFloatingActionButton(onClick = { onAdd() }) {}
    HorizontalFloatingToolbar(expanded = true) {}

    NavigationBar {
        NavigationBarItem(selected = true, onClick = {}, icon = {})
        NavigationBarItem(selected = false, onClick = {}, icon = {})
        NavigationBarItem(selected = false, onClick = {}, icon = {})
        NavigationBarItem(selected = false, onClick = {}, icon = {})
        NavigationBarItem(selected = false, onClick = {}, icon = {})
        NavigationBarItem(selected = false, onClick = {}, icon = {})
    }
}

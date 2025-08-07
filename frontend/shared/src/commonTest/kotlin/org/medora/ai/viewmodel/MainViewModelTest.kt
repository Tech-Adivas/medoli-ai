package org.medora.ai.viewmodel

import kotlinx.coroutines.test.runTest
import org.medora.ai.model.ChatMessage
import org.medora.ai.network.ApiService
import kotlin.test.*

class MainViewModelTest {
    
    @Test
    fun `test sendMessage adds user message immediately`() = runTest {
        val viewModel = MainViewModel()
        val initialMessageCount = viewModel.messages.value.size
        
        viewModel.sendMessage("Hello", "en")
        
        assertEquals(initialMessageCount + 1, viewModel.messages.value.size)
        assertTrue(viewModel.messages.value.last().isUser)
        assertEquals("Hello", viewModel.messages.value.last().text)
    }
    
    @Test
    fun `test setLanguage updates selected language`() = runTest {
        val viewModel = MainViewModel()
        
        viewModel.setLanguage("hi")
        
        assertEquals("hi", viewModel.selectedLanguage.value)
    }
    
    @Test
    fun `test clearMessages removes all messages`() = runTest {
        val viewModel = MainViewModel()
        
        // Add some messages
        viewModel.sendMessage("Hello", "en")
        viewModel.sendMessage("World", "en")
        
        assertTrue(viewModel.messages.value.isNotEmpty())
        
        viewModel.clearMessages()
        
        assertTrue(viewModel.messages.value.isEmpty())
    }
    
    @Test
    fun `test empty message is not sent`() = runTest {
        val viewModel = MainViewModel()
        val initialMessageCount = viewModel.messages.value.size
        
        viewModel.sendMessage("", "en")
        
        assertEquals(initialMessageCount, viewModel.messages.value.size)
    }
    
    @Test
    fun `test blank message is not sent`() = runTest {
        val viewModel = MainViewModel()
        val initialMessageCount = viewModel.messages.value.size
        
        viewModel.sendMessage("   ", "en")
        
        assertEquals(initialMessageCount, viewModel.messages.value.size)
    }
} 
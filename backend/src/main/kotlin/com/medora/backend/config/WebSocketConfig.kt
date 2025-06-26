package com.medora.backend.config

import org.springframework.context.annotation.Configuration
import org.springframework.messaging.simp.config.MessageBrokerRegistry
import org.springframework.web.socket.config.annotation.EnableWebSocketMessageBroker
import org.springframework.web.socket.config.annotation.StompEndpointRegistry
import org.springframework.web.socket.config.annotation.WebSocketMessageBrokerConfigurer

@Configuration
@EnableWebSocketMessageBroker
class WebSocketConfig : WebSocketMessageBrokerConfigurer {

    override fun configureMessageBroker(registry: MessageBrokerRegistry) {
        // Enable simple message broker for pub/sub messaging
        registry.enableSimpleBroker("/topic", "/queue")
        
        // Set application destination prefix for client-to-server messages
        registry.setApplicationDestinationPrefixes("/app")
        
        // Set user destination prefix for private messages
        registry.setUserDestinationPrefix("/user")
    }

    override fun registerStompEndpoints(registry: StompEndpointRegistry) {
        // Register STOMP endpoints
        registry.addEndpoint("/ws")
            .setAllowedOriginPatterns("*") // Allow all origins for development
            .withSockJS() // Enable SockJS fallback for browsers that don't support WebSocket
        
        // Add additional endpoint without SockJS for native WebSocket support
        registry.addEndpoint("/ws-native")
            .setAllowedOriginPatterns("*")
    }
} 
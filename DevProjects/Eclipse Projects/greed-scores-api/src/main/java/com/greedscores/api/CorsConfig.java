package com.greedscores.api;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

/**
 * CORS: which websites are allowed to call this API from a browser.
 * Any website may call it, including downloaded copies of the game
 * (those send Origin "null", so a fixed list would shut them out).
 * That is fine here: the leaderboard is public and takes no secrets,
 * and there is no login or private data behind it. Server-to-server
 * calls (curl, Render health checks) are not affected by this.
 */
@Configuration
public class CorsConfig implements WebMvcConfigurer {

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
                .allowedOriginPatterns("*")
                .allowedMethods("GET", "POST");
    }
}

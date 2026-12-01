package com.greedscores.api;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

/**
 * CORS: which websites are allowed to call this API from a browser.
 * Only the live game and local testing are allowed — any other
 * website's browser calls get refused. Server-to-server calls
 * (curl, Render health checks) are not affected by this.
 */
@Configuration
public class CorsConfig implements WebMvcConfigurer {

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
                .allowedOrigins(
                        "https://games.bradysledger.com",
                        "http://localhost:8000",
                        "http://localhost:8080",
                        "http://localhost:5500")
                .allowedMethods("GET", "POST");
    }
}

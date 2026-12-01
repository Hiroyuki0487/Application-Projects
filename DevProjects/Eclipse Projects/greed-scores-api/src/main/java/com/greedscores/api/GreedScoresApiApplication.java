package com.greedscores.api;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Entry point for the Greed Scores API.
 * This is the only class Spring Boot needs to start the whole app:
 * it finds the controllers and repositories below this package
 * and wires them together automatically.
 */
@SpringBootApplication
public class GreedScoresApiApplication {

    public static void main(String[] args) {
        SpringApplication.run(GreedScoresApiApplication.class, args);
    }
}

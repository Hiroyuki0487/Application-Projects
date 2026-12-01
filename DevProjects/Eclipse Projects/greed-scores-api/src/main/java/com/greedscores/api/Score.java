package com.greedscores.api;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.LocalDateTime;

/**
 * One row in the leaderboard: a single finished game.
 * This class IS the database table — each field is a column,
 * and Spring turns it into a table called "scores" automatically.
 */
@Entity
@Table(name = "scores")
public class Score {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String playerName;
    private int score;
    private int target;
    private String winMode;
    private int playerCount;
    private LocalDateTime datePlayed;
    // True when the winner was a bot; false for a human player.
    private boolean isBot;
    // True when any cheat was turned on for the winner's seat during
    // the round. Only used to keep cheated scores off the leaderboard —
    // it is never shown anywhere.
    private boolean cheatsUsed;

    /** JPA needs a no-args constructor. Never called by our code. */
    protected Score() {
    }

    public Score(String playerName, int score, int target, String winMode, int playerCount) {
        this(playerName, score, target, winMode, playerCount, false, false);
    }

    public Score(String playerName, int score, int target, String winMode, int playerCount, boolean isBot, boolean cheatsUsed) {
        this.playerName = playerName;
        this.score = score;
        this.target = target;
        this.winMode = winMode;
        this.playerCount = playerCount;
        this.datePlayed = LocalDateTime.now();
        this.isBot = isBot;
        this.cheatsUsed = cheatsUsed;
    }

    public Long getId() {
        return id;
    }

    public String getPlayerName() {
        return playerName;
    }

    public int getScore() {
        return score;
    }

    public int getTarget() {
        return target;
    }

    public String getWinMode() {
        return winMode;
    }

    public int getPlayerCount() {
        return playerCount;
    }

    public LocalDateTime getDatePlayed() {
        return datePlayed;
    }

    // Getters named getIsBot / getCheatsUsed so the JSON field names
    // come out as "isBot" and "cheatsUsed", matching what the game sends.
    public boolean getIsBot() {
        return isBot;
    }

    public boolean getCheatsUsed() {
        return cheatsUsed;
    }
}

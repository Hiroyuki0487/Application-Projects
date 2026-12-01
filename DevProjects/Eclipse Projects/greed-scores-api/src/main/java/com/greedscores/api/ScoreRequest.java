package com.greedscores.api;

/**
 * What the game sends when a game ends: just the five fields,
 * no database id, no date — the server fills those in.
 * A record is a short way to say "a bundle of values".
 */
public record ScoreRequest(String playerName, int score, int target, String winMode, int playerCount) {
}

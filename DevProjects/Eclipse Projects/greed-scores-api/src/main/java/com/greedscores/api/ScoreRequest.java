package com.greedscores.api;

/**
 * What the game sends when a game ends: the five result fields plus
 * two flags — isBot (true when the winner was a bot) and cheatsUsed
 * (true when any cheat was turned on for the winner's seat during the
 * round). No database id, no date — the server fills those in.
 * A record is a short way to say "a bundle of values".
 */
public record ScoreRequest(String playerName, int score, int target, String winMode, int playerCount, boolean isBot, boolean cheatsUsed) {
}

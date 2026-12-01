package com.greedscores.api;

import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

/**
 * The database access for scores. No code needed here on purpose:
 * Spring reads the method names and writes the SQL for us.
 * - findByCheatsUsedFalse: every honest score (cheated scores never
 *   appear on the leaderboard), biggest first.
 * - findByWinModeAndCheatsUsedFalse: the same, for one win mode.
 * - findByIsBotFalseAndCheatsUsedFalse: human players only.
 * - findByWinModeAndIsBotFalseAndCheatsUsedFalse: humans, one win mode.
 * - findByPlayerName: one player's rows, biggest score first.
 * Pageable says "give me this many rows, in this order".
 */
public interface ScoreRepository extends JpaRepository<Score, Long> {

    List<Score> findByCheatsUsedFalse(Pageable pageable);

    List<Score> findByWinModeAndCheatsUsedFalse(String winMode, Pageable pageable);

    List<Score> findByIsBotFalseAndCheatsUsedFalse(Pageable pageable);

    List<Score> findByWinModeAndIsBotFalseAndCheatsUsedFalse(String winMode, Pageable pageable);

    List<Score> findByPlayerName(String playerName, Pageable pageable);
}

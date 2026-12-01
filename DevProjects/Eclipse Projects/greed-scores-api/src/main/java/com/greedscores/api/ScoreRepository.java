package com.greedscores.api;

import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

/**
 * The database access for scores. No code needed here on purpose:
 * Spring reads the method names and writes the SQL for us.
 * - findByWinMode: rows for one win mode, biggest score first.
 * - findByPlayerName: one player's rows, biggest score first.
 * Pageable says "give me this many rows, in this order".
 */
public interface ScoreRepository extends JpaRepository<Score, Long> {

    List<Score> findByWinMode(String winMode, Pageable pageable);

    List<Score> findByPlayerName(String playerName, Pageable pageable);
}

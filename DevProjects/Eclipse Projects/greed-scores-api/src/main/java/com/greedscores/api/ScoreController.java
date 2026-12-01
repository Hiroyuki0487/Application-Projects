package com.greedscores.api;

import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import java.util.List;

/**
 * The web endpoints for scores. Each method is one URL:
 * - POST /api/scores → save one finished game.
 * - GET /api/scores/top → best scores, biggest first (limit=10 by default,
 *   add ?winMode=highest to filter to one win mode).
 * - GET /api/scores/player/{name} → that player's best 10 scores.
 */
@RestController
@RequestMapping("/api/scores")
public class ScoreController {

    private final ScoreRepository scores;

    public ScoreController(ScoreRepository scores) {
        this.scores = scores;
    }

    @PostMapping
    public Score submit(@RequestBody ScoreRequest request) {
        Score score = new Score(
                request.playerName(),
                request.score(),
                request.target(),
                request.winMode(),
                request.playerCount());
        return scores.save(score);
    }

    @GetMapping("/top")
    public List<Score> top(
            @RequestParam(defaultValue = "10") int limit,
            @RequestParam(required = false) String winMode) {
        Pageable page = PageRequest.of(0, limit, Sort.by(Sort.Direction.DESC, "score"));
        if (winMode != null && !winMode.isBlank()) {
            return scores.findByWinMode(winMode, page);
        }
        return scores.findAll(page).getContent();
    }

    @GetMapping("/player/{name}")
    public List<Score> byPlayer(@PathVariable String name) {
        Pageable page = PageRequest.of(0, 10, Sort.by(Sort.Direction.DESC, "score"));
        return scores.findByPlayerName(name, page);
    }
}

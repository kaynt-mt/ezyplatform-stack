package com.stackreference.plugin.web.service;

import com.stackreference.plugin.web.response.WebStackReferenceLeaderboardEntryResponse;
import com.tvd12.ezyfox.bean.annotation.EzySingleton;

import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.Collectors;

@EzySingleton
public class WebStackReferenceLeaderboardService {

    public static final String SORT_BY_KILLS = "kills";
    public static final String SORT_BY_GOLD = "gold";

    private static final List<WebStackReferenceLeaderboardEntryResponse> ENTRIES =
        Arrays.asList(
            newEntry("MoonWalker", "Orbit Riders", 28, 4821, 98200, 140),
            newEntry("StarChimp", "Banana Republic", 26, 4410, 120400, 40),
            newEntry("LunaMonkey", "Orbit Riders", 25, 3982, 76100, 300),
            newEntry("Kong99", "Crater Crew", 23, 3570, 64800, 0),
            newEntry("BananaKnight", "Banana Republic", 22, 3311, 88300, 200),
            newEntry("Cosmo_VN", "Saigon Stars", 21, 2987, 51200, 20),
            newEntry("OrbitApe", "Crater Crew", 19, 2540, 47900, 110),
            newEntry("MochiMonk", "Saigon Stars", 18, 2311, 39400, 260)
        );

    public List<WebStackReferenceLeaderboardEntryResponse> getLeaderboard(
        String sortBy,
        int limit
    ) {
        Comparator<WebStackReferenceLeaderboardEntryResponse> comparator =
            Comparator.comparingInt(WebStackReferenceLeaderboardEntryResponse::getLevel);
        if (SORT_BY_KILLS.equals(sortBy)) {
            comparator = Comparator.comparingLong(
                WebStackReferenceLeaderboardEntryResponse::getKills
            );
        } else if (SORT_BY_GOLD.equals(sortBy)) {
            comparator = Comparator.comparingLong(
                WebStackReferenceLeaderboardEntryResponse::getGold
            );
        }
        AtomicInteger rank = new AtomicInteger();
        return ENTRIES
            .stream()
            .sorted(comparator.reversed())
            .limit(Math.max(1, limit))
            .map(it -> new WebStackReferenceLeaderboardEntryResponse(
                rank.incrementAndGet(),
                it.getName(),
                it.getGuild(),
                it.getLevel(),
                it.getKills(),
                it.getGold(),
                it.getAvatarHue()
            ))
            .collect(Collectors.toList());
    }

    private static WebStackReferenceLeaderboardEntryResponse newEntry(
        String name,
        String guild,
        int level,
        long kills,
        long gold,
        int avatarHue
    ) {
        return new WebStackReferenceLeaderboardEntryResponse(
            0,
            name,
            guild,
            level,
            kills,
            gold,
            avatarHue
        );
    }
}

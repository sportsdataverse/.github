# SportsDataverse ecosystem status

_80 public repos · generated 2026-12-14T01:13Z by `.github/workflows/ecosystem-status.yml` · machine-readable twins: `ecosystem.json`, `summary.json` · badges: `badges/`._

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

- [sportsdataverse-data release tags — freshness](#sportsdataverse-data-release-tags--freshness)
- [Producers](#producers)
- [Red default-branch workflows](#red-default-branch-workflows)
- [Open PRs (most idle first)](#open-prs-most-idle-first)
- [Open issues](#open-issues)
- [Release-asset freshness (data producers)](#release-asset-freshness-data-producers)
- [Package repos — latest release](#package-repos--latest-release)
- [Unmapped release tags](#unmapped-release-tags)
- [Warnings](#warnings)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## sportsdataverse-data release tags — freshness

426 tags on `sportsdataverse/sportsdataverse-data`, stalest first (tags with no assets last). `producer` comes from `producers.json`; `through season` is the newest season year in the tag's asset names (SDV end-year convention).

| tag | producer | assets | newest asset | age (d) | through season |
|---|---|---|---|---|---|
| cfb_recruiting_proj | cfbfastR-cfb-data | 11 | 2026-08-06T08:07 | 129.7 | 2025 |
| ncaa_mbb_rapm_within_team | ncaa-mbb-hoops-data | 55 | 2026-08-24T02:01 | 112.0 | 2026 |
| ncaa_wbb_rapm_within_team | ncaa-wbb-hoops-data | 55 | 2026-08-24T02:04 | 112.0 | 2026 |
| ncaa_wbb_rapm | ncaa-wbb-hoops-data | 52 | 2026-08-24T08:32 | 111.7 | 2026 |
| ncaa_mbb_rapm | ncaa-mbb-hoops-data | 52 | 2026-08-24T08:32 | 111.7 | 2026 |
| cfb_team_info | cfbfastR-cfb-data | 52 | 2026-08-27T11:01 | 108.6 | 2026 |
| espn_cfb_teams | cfbfastR-cfb-data | 78 | 2026-08-27T11:09 | 108.6 | 2026 |
| nfl_4th_down_models | nfl-data | 6 | 2026-09-02T18:28 | 102.3 |  |
| phf_pbp |  | 7 | 2026-09-02T18:29 | 102.3 | 2023 |
| phf_player_boxscores |  | 10 | 2026-09-02T18:29 | 102.3 | 2023 |
| phf_schedules |  | 10 | 2026-09-02T18:29 | 102.3 | 2023 |
| phf_team_boxscores |  | 10 | 2026-09-02T18:29 | 102.3 | 2023 |
| pwhl_shootout | fastRhockey-pwhl-data | 7 | 2026-10-08T13:30 | 66.5 | 2026 |
| espn_nba_draft | hoopR-nba-data | 80 | 2026-10-11T11:57 | 63.6 | 2027 |
| wnba_stats_coaches | wehoop-wnba-stats-data | 92 | 2026-10-11T13:12 | 63.5 | 2026 |
| wnba_stats_draft | wehoop-wnba-stats-data | 95 | 2026-10-11T13:12 | 63.5 | 2026 |
| wnba_stats_standings | wehoop-wnba-stats-data | 8 | 2026-10-11T13:14 | 63.5 | 2026 |
| mlb_parks | sdv-reference-data | 2 | 2026-10-11T15:00 | 63.4 |  |
| nfl_ngs_teams | nfl-ngs-data | 33 | 2026-10-12T06:52 | 62.8 | 2026 |
| nba_stats_draft_combine | hoopR-nba-stats-data | 137 | 2026-10-18T14:16 | 56.5 | 2027 |
| wnba_stats_game_rosters | wehoop-wnba-stats-data | 95 | 2026-10-27T13:13 | 47.5 | 2026 |
| ncaa_mfb_teams | ncaa-mfb-football-data | 46 | 2026-10-27T17:13 | 47.3 | 2026 |
| ncaa_mfb_rosters | ncaa-mfb-football-data | 46 | 2026-10-27T17:13 | 47.3 | 2026 |
| nfl_model_pbp_backup_rev7_20261027 | nfl-data | 14 | 2026-10-27T18:09 | 47.3 |  |
| mlb_pbp | baseballr-data | 121 | 2026-10-29T12:33 | 45.5 | 2026 |
| mlb_pitches | baseballr-data | 121 | 2026-10-29T12:34 | 45.5 | 2026 |
| mlb_runners | baseballr-data | 121 | 2026-10-29T12:35 | 45.5 | 2026 |
| mlb_schedules | baseballr-data | 121 | 2026-10-29T12:35 | 45.5 | 2026 |
| wnba_stats_lineups | wehoop-wnba-stats-data | 8 | 2026-10-31T13:13 | 43.5 | 2026 |
| wnba_stats_metric_curves | wehoop-wnba-stats-data | 93 | 2026-10-31T13:13 | 43.5 | 2026 |
| wnba_stats_officials | wehoop-wnba-stats-data | 74 | 2026-10-31T13:13 | 43.5 | 2026 |
| wnba_stats_player_boxscores | wehoop-wnba-stats-data | 8 | 2026-10-31T13:14 | 43.5 | 2026 |
| wnba_stats_player_season_stats | wehoop-wnba-stats-data | 8 | 2026-10-31T13:14 | 43.5 | 2026 |
| wnba_stats_rolling_windows | wehoop-wnba-stats-data | 93 | 2026-10-31T13:14 | 43.5 | 2026 |
| wnba_stats_rosters | wehoop-wnba-stats-data | 95 | 2026-10-31T13:15 | 43.5 | 2026 |
| wnba_stats_shots | wehoop-wnba-stats-data | 95 | 2026-10-31T13:15 | 43.5 | 2026 |
| wnba_stats_team_boxscores | wehoop-wnba-stats-data | 8 | 2026-10-31T13:15 | 43.5 | 2026 |
| wnba_stats_team_season_stats | wehoop-wnba-stats-data | 8 | 2026-10-31T13:16 | 43.5 | 2026 |
| wnba_stats_leaguedash | wehoop-wnba-stats-data | 771 | 2026-10-31T14:06 | 43.5 | 2026 |
| ncaa_mhockey_groups |  | 66 | 2026-11-03T00:16 | 41.0 | 2027 |
| ncaa_whockey_groups |  | 66 | 2026-11-03T00:16 | 41.0 | 2027 |
| mlb_groups | sdv-reference-data | 263 | 2026-11-03T11:20 | 40.6 | 2026 |
| wnba_groups | sdv-reference-data | 75 | 2026-11-03T11:38 | 40.6 | 2026 |
| nba_stats_draft | hoopR-nba-stats-data | 95 | 2026-11-08T14:06 | 35.5 | 2027 |
| mlb_statcast | baseballr-data | 40 | 2026-11-09T13:37 | 34.5 | 2026 |
| espn_wnba_schedules | wehoop-wnba-data | 100 | 2026-11-13T10:18 | 30.6 | 2026 |
| espn_wnba_standings | wehoop-wnba-data | 80 | 2026-11-13T10:19 | 30.6 | 2026 |
| espn_wnba_game_rosters | wehoop-wnba-data | 80 | 2026-11-13T10:19 | 30.6 | 2026 |
| espn_wnba_draft | wehoop-wnba-data | 32 | 2026-11-13T11:16 | 30.6 | 2026 |
| espn_wnba_team_season_stats | wehoop-wnba-data | 95 | 2026-11-13T12:56 | 30.5 | 2026 |
| espn_wnba_player_core | wehoop-wnba-data | 79 | 2026-11-13T13:16 | 30.5 | 2026 |
| wnba_stats_matchups | wehoop-wnba-stats-data | 45 | 2026-11-21T06:29 | 22.8 | 2026 |
| espn_wnba_officials | wehoop-wnba-data | 77 | 2026-11-22T15:03 | 21.4 | 2026 |
| ncaa_baseball_crosswalk | baseballr-data | 5 | 2026-11-25T19:57 | 18.2 |  |
| ncaa_softball_crosswalk |  | 5 | 2026-11-25T19:57 | 18.2 |  |
| ncaa_baseball_groups | sdv-reference-data | 42 | 2026-11-25T19:57 | 18.2 | 2026 |
| ncaa_softball_groups | sdv-reference-data | 98 | 2026-11-25T19:57 | 18.2 | 2026 |
| soccer_transfermarkt |  | 11 | 2026-11-27T05:07 | 16.8 |  |
| cfb_groups | sdv-reference-data | 329 | 2026-11-30T14:37 | 13.4 | 2026 |
| mbb_groups | sdv-reference-data | 67 | 2026-11-30T14:37 | 13.4 | 2027 |
| nba_groups | sdv-reference-data | 129 | 2026-11-30T14:37 | 13.4 | 2027 |
| nfl_groups | sdv-reference-data | 129 | 2026-11-30T14:37 | 13.4 | 2026 |
| nhl_groups | sdv-reference-data | 229 | 2026-11-30T14:37 | 13.4 | 2027 |
| wbb_groups | sdv-reference-data | 67 | 2026-11-30T14:37 | 13.4 | 2027 |
| espn_wnba_player_season_stats | wehoop-wnba-data | 95 | 2026-11-30T19:55 | 13.2 | 2026 |
| cfb_recruits | cfbfastR-cfb-data | 27 | 2026-12-02T16:41 | 11.4 | 2026 |
| nfl_model_artifacts | nfl-data | 31 | 2026-12-03T07:36 | 10.7 |  |
| nhl_pregame_snapshots | fastRhockey-nhl-data | 5 | 2026-12-03T08:07 | 10.7 | 2027 |
| ncaa_baseball_rosters | baseballr-data | 52 | 2026-12-05T02:12 | 9.0 | 2026 |
| ncaa_baseball_teams | baseballr-data | 52 | 2026-12-05T02:14 | 9.0 | 2026 |
| ncaa_baseball_games | baseballr-data | 49 | 2026-12-05T02:19 | 9.0 | 2026 |
| ncaa_baseball_situational_stats | baseballr-data | 49 | 2026-12-05T02:30 | 8.9 | 2026 |
| ncaa_baseball_player_stats | baseballr-data | 49 | 2026-12-05T02:38 | 8.9 | 2026 |
| ncaa_baseball_team_stats | baseballr-data | 49 | 2026-12-05T02:52 | 8.9 | 2026 |
| ncaa_baseball_linescore | baseballr-data | 49 | 2026-12-05T02:57 | 8.9 | 2026 |
| ncaa_baseball_schedules | baseballr-data | 64 | 2026-12-05T03:00 | 8.9 | 2026 |
| ncaa_baseball_pbp | baseballr-data | 56 | 2026-12-05T03:52 | 8.9 | 2026 |
| espn_cfb_model_artifacts | cfbfastR-cfb-data | 1 | 2026-12-05T13:54 | 8.5 |  |
| espn_nba_pbp_pre_order_2026-12 | hoopR-nba-data | 82 | 2026-12-05T15:29 | 8.4 | 2027 |
| espn_wnba_pbp_pre_order_2026-12 | wehoop-wnba-data | 79 | 2026-12-05T15:45 | 8.4 | 2026 |
| espn_mens_college_basketball_pbp_pre_order_2026-12 | hoopR-mbb-data | 73 | 2026-12-05T18:44 | 8.3 | 2027 |
| espn_womens_college_basketball_pbp_pre_order_2026-12 | wehoop-wbb-data | 76 | 2026-12-05T20:46 | 8.2 | 2027 |
| nba_stats_pbp_pre_order_2026-12 | hoopR-nba-stats-data | 94 | 2026-12-05T21:11 | 8.2 | 2027 |
| wnba_stats_pbp_pre_order_2026-12 | wehoop-wnba-stats-data | 99 | 2026-12-05T21:21 | 8.2 | 2026 |
| nba_stats_possessions_pre_order_2026-12 | hoopR-nba-stats-data | 94 | 2026-12-05T21:34 | 8.2 | 2027 |
| wnba_stats_possessions_pre_order_2026-12 | wehoop-wnba-stats-data | 91 | 2026-12-05T21:38 | 8.1 | 2026 |
| nba_stats_lineups_pre_order_2026-12 | hoopR-nba-stats-data | 64 | 2026-12-05T21:47 | 8.1 | 2027 |
| wnba_stats_lineups_pre_order_2026-12 | wehoop-wnba-stats-data | 8 | 2026-12-05T21:47 | 8.1 | 2026 |
| nba_stats_game_lineups_pre_order_2026-12 | hoopR-nba-stats-data | 94 | 2026-12-05T21:53 | 8.1 | 2027 |
| wnba_stats_game_lineups_pre_order_2026-12 | wehoop-wnba-stats-data | 91 | 2026-12-05T21:56 | 8.1 | 2026 |
| wnba_crosswalk | wehoop-wnba-data | 232 | 2026-12-06T17:23 | 7.3 | 2026 |
| cfb_poll_analytics | cfbfastR-cfb-data | 73 | 2026-12-06T21:35 | 7.2 | 2026 |
| cfb_poll_week_summary | cfbfastR-cfb-data | 73 | 2026-12-06T21:36 | 7.2 | 2026 |
| espn_cfb_power_index | cfbfastR-cfb-data | 81 | 2026-12-07T09:33 | 6.7 | 2026 |
| wnba_stats_gravity | wehoop-wnba-stats-data | 9 | 2026-12-07T18:49 | 6.3 | 2026 |
| wnba_stats_shot_quality | wehoop-wnba-stats-data | 9 | 2026-12-07T18:49 | 6.3 | 2026 |
| nfl_players | nfl-data | 5 | 2026-12-07T22:17 | 6.1 |  |
| nfl_espn_qbr | nfl-data | 6 | 2026-12-07T22:21 | 6.1 |  |
| cfb_fpi_weekly | cfbfastR-cfb-data | 70 | 2026-12-08T03:16 | 5.9 | 2026 |
| nba_stats_coaches | hoopR-nba-stats-data | 97 | 2026-12-08T19:20 | 5.2 | 2027 |
| venues |  | 2 | 2026-12-11T06:21 | 2.8 |  |
| ncaa_mbb_team_ids | ncaa-mbb-hoops-data | 58 | 2026-12-11T12:30 | 2.5 | 2027 |
| ncaa_mbb_team_rosters | ncaa-mbb-hoops-data | 58 | 2026-12-11T12:32 | 2.5 | 2027 |
| nfl_ngs_schedules | nfl-ngs-data | 41 | 2026-12-11T12:48 | 2.5 | 2026 |
| nfl_ngs_passing | nfl-ngs-data | 27 | 2026-12-11T12:48 | 2.5 | 2026 |
| nfl_ngs_receiving | nfl-ngs-data | 27 | 2026-12-11T12:49 | 2.5 | 2026 |
| nfl_ngs_statboard_leaders | nfl-ngs-data | 27 | 2026-12-11T12:49 | 2.5 | 2026 |
| ncaa_wbb_team_ids | ncaa-wbb-hoops-data | 58 | 2026-12-11T12:50 | 2.5 | 2027 |
| nfl_ngs_gamecenter_passers | nfl-ngs-data | 41 | 2026-12-11T12:51 | 2.5 | 2026 |
| nfl_ngs_gamecenter_rushers | nfl-ngs-data | 29 | 2026-12-11T12:51 | 2.5 | 2026 |
| nfl_ngs_gamecenter_receivers | nfl-ngs-data | 29 | 2026-12-11T12:51 | 2.5 | 2026 |
| ncaa_wbb_team_rosters | ncaa-wbb-hoops-data | 58 | 2026-12-11T12:51 | 2.5 | 2027 |
| nfl_ngs_gamecenter_pass_rushers | nfl-ngs-data | 27 | 2026-12-11T12:52 | 2.5 | 2026 |
| nfl_ngs_gamecenter_leaders | nfl-ngs-data | 27 | 2026-12-11T12:52 | 2.5 | 2026 |
| nfl_ngs_highlights | nfl-ngs-data | 23 | 2026-12-11T12:52 | 2.5 | 2026 |
| nfl_ngs_highlight_participation | nfl-ngs-data | 23 | 2026-12-11T12:58 | 2.5 | 2026 |
| nfl_ngs_highlight_events | nfl-ngs-data | 23 | 2026-12-11T13:04 | 2.5 | 2026 |
| nfl_ngs_highlight_tracking | nfl-ngs-data | 14 | 2026-12-11T13:05 | 2.5 | 2026 |
| nhl_xg_models |  | 12 | 2026-12-11T15:12 | 2.4 |  |
| wnba_stats_game_lineups | wehoop-wnba-stats-data | 91 | 2026-12-11T16:13 | 2.4 | 2026 |
| wnba_stats_pbp | wehoop-wnba-stats-data | 99 | 2026-12-11T16:13 | 2.4 | 2026 |
| wnba_stats_possessions | wehoop-wnba-stats-data | 91 | 2026-12-11T16:13 | 2.4 | 2026 |
| espn_wnba_team_boxscores | wehoop-wnba-data | 76 | 2026-12-11T17:47 | 2.3 | 2026 |
| espn_wnba_player_boxscores | wehoop-wnba-data | 79 | 2026-12-11T17:48 | 2.3 | 2026 |
| nfl_ratings_weekly | nfl-data | 32 | 2026-12-11T19:23 | 2.2 | 2026 |
| espn_wnba_pbp | wehoop-wnba-data | 79 | 2026-12-12T00:04 | 2.0 | 2026 |
| espn_wnba_shots | wehoop-wnba-data | 80 | 2026-12-12T00:04 | 2.0 | 2026 |
| mlb_hitting_models | baseballr-data | 182 | 2026-12-12T02:46 | 1.9 | 2026 |
| mlb_fielding_models | baseballr-data | 221 | 2026-12-12T02:49 | 1.9 | 2026 |
| mlb_pitching_models | baseballr-data | 221 | 2026-12-12T02:51 | 1.9 | 2026 |
| mlb_game_state | baseballr-data | 149 | 2026-12-12T05:39 | 1.8 | 2026 |
| nfl_ngs_rushing | nfl-ngs-data | 27 | 2026-12-12T12:48 | 1.5 | 2026 |
| nfl_ngs_leaders | nfl-ngs-data | 27 | 2026-12-12T12:49 | 1.5 | 2026 |
| nba_stats_game_matchups | hoopR-nba-stats-data | 34 | 2026-12-12T22:55 | 1.1 | 2027 |
| nba_stats_handle_scores | hoopR-nba-stats-data | 8 | 2026-12-12T22:55 | 1.1 | 2027 |
| nba_stats_zone_defense | hoopR-nba-stats-data | 8 | 2026-12-12T22:57 | 1.1 | 2027 |
| wnba_stats_player_game_logs | wehoop-wnba-stats-data | 95 | 2026-12-13T03:25 | 0.9 | 2026 |
| wnba_stats_schedules | wehoop-wnba-stats-data | 105 | 2026-12-13T03:25 | 0.9 | 2026 |
| mbb_ratings | hoopR-mbb-data | 27 | 2026-12-13T04:58 | 0.8 | 2027 |
| mbb_player_value | hoopR-mbb-data | 28 | 2026-12-13T04:58 | 0.8 | 2027 |
| wbb_ratings | wehoop-wbb-data | 24 | 2026-12-13T04:58 | 0.8 | 2027 |
| wbb_player_value | wehoop-wbb-data | 20 | 2026-12-13T04:59 | 0.8 | 2027 |
| espn_cfb_injuries | cfbfastR-cfb-data | 3 | 2026-12-13T05:07 | 0.8 | 2026 |
| espn_mlb_injuries | cfbfastR-cfb-data | 3 | 2026-12-13T05:07 | 0.8 | 2026 |
| espn_nba_injuries | cfbfastR-cfb-data | 3 | 2026-12-13T05:07 | 0.8 | 2027 |
| espn_nfl_injuries | cfbfastR-cfb-data | 3 | 2026-12-13T05:07 | 0.8 | 2026 |
| espn_nhl_injuries | cfbfastR-cfb-data | 4 | 2026-12-13T05:07 | 0.8 | 2027 |
| espn_wnba_injuries | cfbfastR-cfb-data | 3 | 2026-12-13T05:07 | 0.8 | 2026 |
| espn_mlb_depthcharts | cfbfastR-cfb-data | 3 | 2026-12-13T05:10 | 0.8 | 2026 |
| espn_nba_depthcharts | cfbfastR-cfb-data | 3 | 2026-12-13T05:10 | 0.8 | 2027 |
| espn_nfl_depthcharts | cfbfastR-cfb-data | 3 | 2026-12-13T05:10 | 0.8 | 2026 |
| pwhl_xg_pbp | fastRhockey-pwhl-data | 17 | 2026-12-13T05:26 | 0.8 | 2027 |
| nhl_skater_boxscores | fastRhockey-nhl-data | 58 | 2026-12-13T08:05 | 0.7 | 2027 |
| nhl_goalie_boxscores | fastRhockey-nhl-data | 58 | 2026-12-13T08:06 | 0.7 | 2027 |
| nhl_team_boxscores | fastRhockey-nhl-data | 58 | 2026-12-13T08:06 | 0.7 | 2027 |
| nhl_game_info | fastRhockey-nhl-data | 58 | 2026-12-13T08:06 | 0.7 | 2027 |
| nhl_game_rosters | fastRhockey-nhl-data | 58 | 2026-12-13T08:06 | 0.7 | 2027 |
| nhl_scoring | fastRhockey-nhl-data | 58 | 2026-12-13T08:07 | 0.7 | 2027 |
| nhl_penalties | fastRhockey-nhl-data | 58 | 2026-12-13T08:07 | 0.7 | 2027 |
| nhl_scratches | fastRhockey-nhl-data | 58 | 2026-12-13T08:07 | 0.7 | 2027 |
| nhl_linescore | fastRhockey-nhl-data | 58 | 2026-12-13T08:07 | 0.7 | 2027 |
| nhl_three_stars | fastRhockey-nhl-data | 58 | 2026-12-13T08:07 | 0.7 | 2027 |
| nhl_officials | fastRhockey-nhl-data | 58 | 2026-12-13T08:07 | 0.7 | 2027 |
| nhl_shots_by_period | fastRhockey-nhl-data | 58 | 2026-12-13T08:08 | 0.7 | 2027 |
| nhl_shootout | fastRhockey-nhl-data | 58 | 2026-12-13T08:08 | 0.7 | 2027 |
| nhl_player_boxscores | fastRhockey-nhl-data | 58 | 2026-12-13T08:08 | 0.7 | 2027 |
| nhl_rosters | fastRhockey-nhl-data | 58 | 2026-12-13T08:08 | 0.7 | 2027 |
| espn_nfl_pbp | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_qa | nfl-data | 51 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_team_box | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_player_box | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_team | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_passing | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_rushing | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_receiving | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_defensive | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_turnover | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_drives | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_situational | nfl-data | 26 | 2026-12-13T08:25 | 0.7 | 2026 |
| espn_nfl_adv_defensive_players | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_specialists | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_play_participants | nfl-data | 14 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_drives | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_player_usage | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_position_group_usage | nfl-data | 14 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_tackles | nfl-data | 14 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_position_group_tackles | nfl-data | 14 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_team_usage | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_drive_scripting | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_st_kickers | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_st_punters | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_st_returners | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_st_blocks | nfl-data | 23 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_adv_st_team | nfl-data | 26 | 2026-12-13T08:26 | 0.7 | 2026 |
| espn_nfl_usage_players | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_position_groups | nfl-data | 14 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_tackles | nfl-data | 14 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_position_group_tackles | nfl-data | 14 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_teams | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_drive_scripting | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_st_kickers | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_st_punters | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_st_returners | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_st_blocks | nfl-data | 23 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_usage_st_team | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_team_tendencies | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_coach_tendencies | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| nfl_rolling_windows | nfl-data | 26 | 2026-12-13T08:27 | 0.7 | 2026 |
| espn_nfl_coach_careers | nfl-data | 1 | 2026-12-13T08:28 | 0.7 |  |
| nfl_paper_index_games | nfl-data | 29 | 2026-12-13T08:28 | 0.7 | 2026 |
| nfl_rosters | nfl-data | 29 | 2026-12-13T08:48 | 0.7 | 2026 |
| nba_player_impact | hoopR-nba-stats-data | 192 | 2026-12-13T09:00 | 0.7 | 2027 |
| espn_cfb_rosters | cfbfastR-cfb-data | 76 | 2026-12-13T09:39 | 0.6 | 2026 |
| espn_cfb_team_box | cfbfastR-cfb-data | 95 | 2026-12-13T09:48 | 0.6 | 2026 |
| espn_cfb_drives | cfbfastR-cfb-data | 95 | 2026-12-13T09:48 | 0.6 | 2026 |
| espn_cfb_player_box | cfbfastR-cfb-data | 95 | 2026-12-13T09:48 | 0.6 | 2026 |
| espn_cfb_play_participants | cfbfastR-cfb-data | 55 | 2026-12-13T09:48 | 0.6 | 2026 |
| espn_cfb_betting | cfbfastR-cfb-data | 95 | 2026-12-13T09:49 | 0.6 | 2026 |
| espn_cfb_schedules | cfbfastR-cfb-data | 95 | 2026-12-13T09:49 | 0.6 | 2026 |
| espn_cfb_linescores | cfbfastR-cfb-data | 95 | 2026-12-13T09:49 | 0.6 | 2026 |
| espn_cfb_game_rosters | cfbfastR-cfb-data | 95 | 2026-12-13T09:50 | 0.6 | 2026 |
| cfb_schedules | cfbfastR-cfb-data | 80 | 2026-12-13T09:52 | 0.6 | 2026 |
| cfb_model_artifacts | cfbfastR-cfb-data | 38 | 2026-12-13T09:54 | 0.6 |  |
| cfb_matchup_features | cfbfastR-cfb-data | 43 | 2026-12-13T09:57 | 0.6 | 2026 |
| cfb_team_portal | cfbfastR-cfb-data | 14 | 2026-12-13T10:05 | 0.6 | 2026 |
| wnba_current_impact | wehoop-wnba-stats-data | 62 | 2026-12-13T10:06 | 0.6 | 2026 |
| espn_cfb_adv_st_blocks | cfbfastR-cfb-data | 61 | 2026-12-13T10:17 | 0.6 | 2026 |
| espn_cfb_usage_st_blocks | cfbfastR-cfb-data | 61 | 2026-12-13T10:21 | 0.6 | 2026 |
| wnba_player_impact | wehoop-wnba-stats-data | 186 | 2026-12-13T10:29 | 0.6 | 2026 |
| cfb_matchup_line | cfbfastR-cfb-data | 40 | 2026-12-13T10:39 | 0.6 | 2026 |
| espn_cfb_adv_tackles | cfbfastR-cfb-data | 43 | 2026-12-13T11:15 | 0.6 | 2026 |
| espn_cfb_adv_position_group_tackles | cfbfastR-cfb-data | 43 | 2026-12-13T11:16 | 0.6 | 2026 |
| espn_cfb_usage_tackles | cfbfastR-cfb-data | 43 | 2026-12-13T11:20 | 0.6 | 2026 |
| espn_cfb_usage_position_group_tackles | cfbfastR-cfb-data | 43 | 2026-12-13T11:21 | 0.6 | 2026 |
| espn_mens_college_basketball_team_boxscores | hoopR-mbb-data | 79 | 2026-12-13T11:37 | 0.6 | 2027 |
| espn_mens_college_basketball_player_boxscores | hoopR-mbb-data | 79 | 2026-12-13T11:38 | 0.6 | 2027 |
| espn_mens_college_basketball_player_core | hoopR-mbb-data | 79 | 2026-12-13T11:47 | 0.6 | 2027 |
| espn_mens_college_basketball_schedules | hoopR-mbb-data | 88 | 2026-12-13T11:48 | 0.6 | 2027 |
| espn_mens_college_basketball_shots | hoopR-mbb-data | 74 | 2026-12-13T11:48 | 0.6 | 2027 |
| espn_mens_college_basketball_rosters | hoopR-mbb-data | 14 | 2026-12-13T11:49 | 0.6 | 2027 |
| espn_mens_college_basketball_player_season_stats | hoopR-mbb-data | 80 | 2026-12-13T11:59 | 0.6 | 2027 |
| espn_mens_college_basketball_team_season_stats | hoopR-mbb-data | 80 | 2026-12-13T11:59 | 0.6 | 2027 |
| espn_mens_college_basketball_standings | hoopR-mbb-data | 80 | 2026-12-13T12:00 | 0.6 | 2027 |
| espn_mens_college_basketball_game_rosters | hoopR-mbb-data | 83 | 2026-12-13T12:02 | 0.5 | 2027 |
| espn_mens_college_basketball_officials | hoopR-mbb-data | 77 | 2026-12-13T12:02 | 0.5 | 2027 |
| espn_mens_college_basketball_pbp | hoopR-mbb-data | 73 | 2026-12-13T12:09 | 0.5 | 2027 |
| ncaa_mbb_schedule | ncaa-mbb-hoops-data | 58 | 2026-12-13T12:32 | 0.5 | 2027 |
| espn_nba_player_boxscores | hoopR-nba-data | 106 | 2026-12-13T12:34 | 0.5 | 2027 |
| ncaa_mbb_rosters | ncaa-mbb-hoops-data | 58 | 2026-12-13T12:34 | 0.5 | 2027 |
| espn_nba_player_core | hoopR-nba-data | 106 | 2026-12-13T12:34 | 0.5 | 2027 |
| espn_nba_schedules | hoopR-nba-data | 112 | 2026-12-13T12:35 | 0.5 | 2027 |
| espn_nba_shots | hoopR-nba-data | 83 | 2026-12-13T12:35 | 0.5 | 2027 |
| espn_nba_rosters | hoopR-nba-data | 14 | 2026-12-13T12:35 | 0.5 | 2027 |
| espn_nba_player_season_stats | hoopR-nba-data | 107 | 2026-12-13T12:36 | 0.5 | 2027 |
| espn_nba_team_season_stats | hoopR-nba-data | 107 | 2026-12-13T12:36 | 0.5 | 2027 |
| espn_nba_standings | hoopR-nba-data | 83 | 2026-12-13T12:36 | 0.5 | 2027 |
| espn_nba_game_rosters | hoopR-nba-data | 107 | 2026-12-13T12:37 | 0.5 | 2027 |
| espn_nba_officials | hoopR-nba-data | 107 | 2026-12-13T12:37 | 0.5 | 2027 |
| ncaa_mbb_pbp | ncaa-mbb-hoops-data | 58 | 2026-12-13T12:41 | 0.5 | 2027 |
| ncaa_mbb_player_box | ncaa-mbb-hoops-data | 58 | 2026-12-13T12:42 | 0.5 | 2027 |
| ncaa_mbb_team_box | ncaa-mbb-hoops-data | 58 | 2026-12-13T12:44 | 0.5 | 2027 |
| ncaa_mbb_lineups | ncaa-mbb-hoops-data | 58 | 2026-12-13T12:45 | 0.5 | 2027 |
| ncaa_mbb_matchup_stints | ncaa-mbb-hoops-data | 58 | 2026-12-13T12:47 | 0.5 | 2027 |
| ncaa_mbb_possessions | ncaa-mbb-hoops-data | 58 | 2026-12-13T12:48 | 0.5 | 2027 |
| ncaa_mbb_shots | ncaa-mbb-hoops-data | 31 | 2026-12-13T12:49 | 0.5 | 2027 |
| ncaa_wbb_schedule | ncaa-wbb-hoops-data | 58 | 2026-12-13T12:52 | 0.5 | 2027 |
| ncaa_wbb_rosters | ncaa-wbb-hoops-data | 58 | 2026-12-13T12:53 | 0.5 | 2027 |
| ncaa_wbb_pbp | ncaa-wbb-hoops-data | 58 | 2026-12-13T12:59 | 0.5 | 2027 |
| ncaa_wbb_player_box | ncaa-wbb-hoops-data | 58 | 2026-12-13T13:01 | 0.5 | 2027 |
| ncaa_wbb_team_box | ncaa-wbb-hoops-data | 58 | 2026-12-13T13:02 | 0.5 | 2027 |
| ncaa_wbb_lineups | ncaa-wbb-hoops-data | 58 | 2026-12-13T13:03 | 0.5 | 2027 |
| ncaa_wbb_matchup_stints | ncaa-wbb-hoops-data | 58 | 2026-12-13T13:05 | 0.5 | 2027 |
| ncaa_wbb_possessions | ncaa-wbb-hoops-data | 58 | 2026-12-13T13:06 | 0.5 | 2027 |
| ncaa_wbb_shots | ncaa-wbb-hoops-data | 31 | 2026-12-13T13:07 | 0.5 | 2027 |
| espn_cfb_adv_defensive_players | cfbfastR-cfb-data | 73 | 2026-12-13T14:29 | 0.4 | 2026 |
| nfl_team_summaries | nfl-data | 30 | 2026-12-13T15:10 | 0.4 | 2026 |
| nfl_passing | nfl-data | 30 | 2026-12-13T15:10 | 0.4 | 2026 |
| nfl_rushing | nfl-data | 30 | 2026-12-13T15:10 | 0.4 | 2026 |
| nfl_receiving | nfl-data | 30 | 2026-12-13T15:10 | 0.4 | 2026 |
| nfl_percentiles | nfl-data | 30 | 2026-12-13T15:10 | 0.4 | 2026 |
| nfl_player_percentiles | nfl-data | 30 | 2026-12-13T15:10 | 0.4 | 2026 |
| nfl_league_averages | nfl-data | 30 | 2026-12-13T15:10 | 0.4 | 2026 |
| nfl_team_opponent_splits | nfl-data | 30 | 2026-12-13T15:10 | 0.4 | 2026 |
| nfl_metric_curves | nfl-data | 32 | 2026-12-13T15:11 | 0.4 | 2026 |
| nfl_defense_vs_position | nfl-data | 32 | 2026-12-13T15:11 | 0.4 | 2026 |
| nfl_team_adjustment_ledger | nfl-data | 89 | 2026-12-13T15:11 | 0.4 | 2026 |
| nfl_model_pbp | nfl-data | 173 | 2026-12-13T15:11 | 0.4 | 2026 |
| nfl_player_stats | nfl-data | 5 | 2026-12-13T15:12 | 0.4 |  |
| nfl_team_stats | nfl-data | 5 | 2026-12-13T15:13 | 0.4 |  |
| nba_stats_schedules | hoopR-nba-stats-data | 98 | 2026-12-13T15:17 | 0.4 | 2027 |
| nba_stats_pbp | hoopR-nba-stats-data | 94 | 2026-12-13T15:18 | 0.4 | 2027 |
| nba_stats_possessions | hoopR-nba-stats-data | 94 | 2026-12-13T15:18 | 0.4 | 2027 |
| nba_stats_game_lineups | hoopR-nba-stats-data | 94 | 2026-12-13T15:18 | 0.4 | 2027 |
| nba_stats_leaguedash | hoopR-nba-stats-data | 871 | 2026-12-13T15:20 | 0.4 | 2027 |
| nba_stats_synergy | hoopR-nba-stats-data | 830 | 2026-12-13T15:22 | 0.4 | 2027 |
| nba_stats_matchups | hoopR-nba-stats-data | 78 | 2026-12-13T15:22 | 0.4 | 2027 |
| nba_stats_hustle | hoopR-nba-stats-data | 94 | 2026-12-13T15:22 | 0.4 | 2027 |
| ncaa_mfb_schedule | ncaa-mfb-football-data | 46 | 2026-12-13T15:50 | 0.4 | 2026 |
| nfl_player_war | nfl-data | 68 | 2026-12-13T16:22 | 0.4 | 2026 |
| nba_crosswalk | hoopR-nba-data | 241 | 2026-12-13T16:31 | 0.4 | 2027 |
| cfb_defense_vs_position | cfbfastR-cfb-data | 43 | 2026-12-13T17:50 | 0.3 | 2026 |
| espn_cfb_adv_position_group_usage | cfbfastR-cfb-data | 43 | 2026-12-13T17:55 | 0.3 | 2026 |
| espn_cfb_usage_position_groups | cfbfastR-cfb-data | 43 | 2026-12-13T17:58 | 0.3 | 2026 |
| nhl_pbp_full | fastRhockey-nhl-data | 58 | 2026-12-13T19:30 | 0.2 | 2027 |
| nhl_shifts | fastRhockey-nhl-data | 58 | 2026-12-13T19:30 | 0.2 | 2027 |
| nhl_pbp_lite | fastRhockey-nhl-data | 109 | 2026-12-13T19:31 | 0.2 | 2027 |
| nhl_schedules | fastRhockey-nhl-data | 64 | 2026-12-13T19:31 | 0.2 | 2027 |
| nba_shot_value | hoopR-nba-stats-data | 183 | 2026-12-13T19:43 | 0.2 | 2026 |
| nba_playtype | hoopR-nba-stats-data | 36 | 2026-12-13T19:43 | 0.2 | 2026 |
| nba_play_context | hoopR-nba-stats-data | 363 | 2026-12-13T22:01 | 0.1 | 2026 |
| nba_tracking_value | hoopR-nba-stats-data | 42 | 2026-12-13T22:04 | 0.1 | 2026 |
| espn_cfb_adv_specialists | cfbfastR-cfb-data | 73 | 2026-12-13T22:10 | 0.1 | 2026 |
| wnba_shot_value | wehoop-wnba-stats-data | 183 | 2026-12-13T22:11 | 0.1 | 2026 |
| wnba_playtype_impact | wehoop-wnba-stats-data | 15 | 2026-12-13T22:11 | 0.1 | 2026 |
| espn_wnba_rosters | wehoop-wnba-data | 14 | 2026-12-13T22:29 | 0.1 | 2026 |
| nba_stats_dunk_scores | hoopR-nba-stats-data | 11 | 2026-12-13T22:37 | 0.1 | 2027 |
| nba_stats_game_report_moments | hoopR-nba-stats-data | 5 | 2026-12-13T22:37 | 0.1 | 2027 |
| nba_stats_game_report_shots | hoopR-nba-stats-data | 5 | 2026-12-13T22:37 | 0.1 | 2027 |
| nba_stats_game_report_spotlights | hoopR-nba-stats-data | 5 | 2026-12-13T22:37 | 0.1 | 2027 |
| nba_stats_game_rosters | hoopR-nba-stats-data | 97 | 2026-12-13T22:38 | 0.1 | 2027 |
| nba_stats_gravity | hoopR-nba-stats-data | 8 | 2026-12-13T22:38 | 0.1 | 2027 |
| nba_stats_injury_report | hoopR-nba-stats-data | 29 | 2026-12-13T22:38 | 0.1 | 2027 |
| nba_stats_leverage | hoopR-nba-stats-data | 8 | 2026-12-13T22:38 | 0.1 | 2027 |
| nba_stats_lineups | hoopR-nba-stats-data | 64 | 2026-12-13T22:38 | 0.1 | 2027 |
| nba_stats_metric_curves | hoopR-nba-stats-data | 95 | 2026-12-13T22:38 | 0.1 | 2027 |
| nba_stats_officials | hoopR-nba-stats-data | 97 | 2026-12-13T22:39 | 0.1 | 2027 |
| nba_stats_player_boxscores | hoopR-nba-stats-data | 106 | 2026-12-13T22:39 | 0.1 | 2027 |
| nba_stats_player_game_logs | hoopR-nba-stats-data | 97 | 2026-12-13T22:39 | 0.1 | 2027 |
| nba_stats_player_season_stats | hoopR-nba-stats-data | 97 | 2026-12-13T22:40 | 0.1 | 2027 |
| nba_stats_rolling_windows | hoopR-nba-stats-data | 95 | 2026-12-13T22:41 | 0.1 | 2027 |
| nba_stats_rosters | hoopR-nba-stats-data | 97 | 2026-12-13T22:41 | 0.1 | 2027 |
| nba_stats_shot_quality | hoopR-nba-stats-data | 8 | 2026-12-13T22:41 | 0.1 | 2027 |
| nba_stats_shots | hoopR-nba-stats-data | 97 | 2026-12-13T22:41 | 0.1 | 2027 |
| nba_stats_standings | hoopR-nba-stats-data | 97 | 2026-12-13T22:41 | 0.1 | 2027 |
| nba_stats_team_boxscores | hoopR-nba-stats-data | 106 | 2026-12-13T22:42 | 0.1 | 2027 |
| nba_stats_team_game_logs | hoopR-nba-stats-data | 97 | 2026-12-13T22:42 | 0.1 | 2027 |
| espn_cfb_adv_turnover | cfbfastR-cfb-data | 73 | 2026-12-13T22:42 | 0.1 | 2026 |
| nba_stats_team_season_stats | hoopR-nba-stats-data | 97 | 2026-12-13T22:42 | 0.1 | 2027 |
| espn_nba_pbp | hoopR-nba-data | 82 | 2026-12-13T22:46 | 0.1 | 2027 |
| espn_nba_team_boxscores | hoopR-nba-data | 106 | 2026-12-13T22:46 | 0.1 | 2027 |
| ncaa_mfb_pbp | ncaa-mfb-football-data | 46 | 2026-12-13T22:47 | 0.1 | 2026 |
| ncaa_mfb_pbp_cfbfastr | ncaa-mfb-football-data | 46 | 2026-12-13T22:47 | 0.1 | 2026 |
| ncaa_mfb_team_stats | ncaa-mfb-football-data | 46 | 2026-12-13T22:48 | 0.1 | 2026 |
| ncaa_mfb_player_stats | ncaa-mfb-football-data | 46 | 2026-12-13T22:48 | 0.1 | 2026 |
| ncaa_mfb_drives | ncaa-mfb-football-data | 46 | 2026-12-13T22:48 | 0.1 | 2026 |
| ncaa_mfb_officials | ncaa-mfb-football-data | 46 | 2026-12-13T22:48 | 0.1 | 2026 |
| ncaa_mfb_linescore | ncaa-mfb-football-data | 46 | 2026-12-13T22:48 | 0.1 | 2026 |
| ncaa_mfb_qa | ncaa-mfb-football-data | 60 | 2026-12-13T22:49 | 0.1 | 2026 |
| espn_cfb_adv_st_returners | cfbfastR-cfb-data | 73 | 2026-12-13T22:56 | 0.1 | 2026 |
| cfbfastR_cfb_pbp | cfbfastR-data | 54 | 2026-12-13T23:04 | 0.1 | 2026 |
| espn_womens_college_basketball_team_boxscores | wehoop-wbb-data | 76 | 2026-12-13T23:06 | 0.1 | 2027 |
| espn_womens_college_basketball_player_boxscores | wehoop-wbb-data | 76 | 2026-12-13T23:08 | 0.1 | 2027 |
| espn_womens_college_basketball_player_core | wehoop-wbb-data | 76 | 2026-12-13T23:10 | 0.1 | 2027 |
| espn_womens_college_basketball_schedules | wehoop-wbb-data | 91 | 2026-12-13T23:10 | 0.1 | 2027 |
| espn_womens_college_basketball_shots | wehoop-wbb-data | 77 | 2026-12-13T23:11 | 0.1 | 2027 |
| espn_womens_college_basketball_rosters | wehoop-wbb-data | 11 | 2026-12-13T23:11 | 0.1 | 2027 |
| espn_womens_college_basketball_player_season_stats | wehoop-wbb-data | 59 | 2026-12-13T23:13 | 0.1 | 2027 |
| espn_womens_college_basketball_team_season_stats | wehoop-wbb-data | 58 | 2026-12-13T23:14 | 0.1 | 2027 |
| espn_womens_college_basketball_standings | wehoop-wbb-data | 86 | 2026-12-13T23:14 | 0.1 | 2027 |
| espn_womens_college_basketball_game_rosters | wehoop-wbb-data | 77 | 2026-12-13T23:15 | 0.1 | 2027 |
| espn_womens_college_basketball_officials | wehoop-wbb-data | 47 | 2026-12-13T23:16 | 0.1 | 2027 |
| wbb_crosswalk | wehoop-wbb-data | 175 | 2026-12-13T23:20 | 0.1 | 2027 |
| espn_womens_college_basketball_pbp | wehoop-wbb-data | 76 | 2026-12-13T23:24 | 0.1 | 2027 |
| mbb_crosswalk | hoopR-mbb-data | 223 | 2026-12-13T23:52 | 0.1 | 2027 |
| cfb_crosswalk | cfbfastR-cfb-data | 59 | 2026-12-14T00:01 | 0.1 | 2026 |
| pwhl_pbp | fastRhockey-pwhl-data | 17 | 2026-12-14T00:17 | 0.0 | 2027 |
| pwhl_shifts | fastRhockey-pwhl-data | 16 | 2026-12-14T00:17 | 0.0 | 2027 |
| pwhl_skater_boxscores | fastRhockey-pwhl-data | 16 | 2026-12-14T00:17 | 0.0 | 2027 |
| pwhl_goalie_boxscores | fastRhockey-pwhl-data | 16 | 2026-12-14T00:17 | 0.0 | 2027 |
| pwhl_team_boxscores | fastRhockey-pwhl-data | 16 | 2026-12-14T00:18 | 0.0 | 2027 |
| pwhl_game_info | fastRhockey-pwhl-data | 16 | 2026-12-14T00:18 | 0.0 | 2027 |
| pwhl_game_rosters | fastRhockey-pwhl-data | 16 | 2026-12-14T00:18 | 0.0 | 2027 |
| pwhl_scoring_summary | fastRhockey-pwhl-data | 16 | 2026-12-14T00:18 | 0.0 | 2027 |
| pwhl_penalty_summary | fastRhockey-pwhl-data | 16 | 2026-12-14T00:18 | 0.0 | 2027 |
| pwhl_three_stars | fastRhockey-pwhl-data | 16 | 2026-12-14T00:18 | 0.0 | 2027 |
| pwhl_officials | fastRhockey-pwhl-data | 16 | 2026-12-14T00:18 | 0.0 | 2027 |
| pwhl_shots_by_period | fastRhockey-pwhl-data | 16 | 2026-12-14T00:19 | 0.0 | 2027 |
| pwhl_player_boxscores | fastRhockey-pwhl-data | 16 | 2026-12-14T00:19 | 0.0 | 2027 |
| pwhl_rosters | fastRhockey-pwhl-data | 16 | 2026-12-14T00:19 | 0.0 | 2027 |
| pwhl_schedules | fastRhockey-pwhl-data | 22 | 2026-12-14T00:19 | 0.0 | 2027 |
| espn_cfb_usage_st_returners | cfbfastR-cfb-data | 73 | 2026-12-14T00:23 | 0.0 | 2026 |
| espn_cfb_adv_defensive | cfbfastR-cfb-data | 73 | 2026-12-14T00:33 | 0.0 | 2026 |
| espn_cfb_adv_drives | cfbfastR-cfb-data | 73 | 2026-12-14T00:34 | 0.0 | 2026 |
| cfb_team_talent | cfbfastR-cfb-data | 25 | 2026-12-14T00:41 | 0.0 | 2026 |
| espn_cfb_coach_careers | cfbfastR-cfb-data | 5 | 2026-12-14T00:49 | 0.0 |  |
| espn_cfb_pbp | cfbfastR-cfb-data | 73 | 2026-12-14T00:55 | 0.0 | 2026 |
| espn_cfb_adv_team | cfbfastR-cfb-data | 73 | 2026-12-14T00:57 | 0.0 | 2026 |
| espn_cfb_adv_passing | cfbfastR-cfb-data | 73 | 2026-12-14T00:57 | 0.0 | 2026 |
| espn_cfb_adv_rushing | cfbfastR-cfb-data | 73 | 2026-12-14T00:57 | 0.0 | 2026 |
| espn_cfb_adv_receiving | cfbfastR-cfb-data | 73 | 2026-12-14T00:57 | 0.0 | 2026 |
| espn_cfb_adv_situational | cfbfastR-cfb-data | 73 | 2026-12-14T00:58 | 0.0 | 2026 |
| cfb_metric_curves | cfbfastR-cfb-data | 73 | 2026-12-14T00:58 | 0.0 | 2026 |
| espn_cfb_adv_team_gamelog | cfbfastR-cfb-data | 73 | 2026-12-14T00:58 | 0.0 | 2026 |
| cfb_paper_index_games | cfbfastR-cfb-data | 73 | 2026-12-14T00:58 | 0.0 | 2026 |
| cfb_team_opponent_splits | cfbfastR-cfb-data | 73 | 2026-12-14T00:58 | 0.0 | 2026 |
| espn_cfb_team_tendencies | cfbfastR-cfb-data | 73 | 2026-12-14T00:59 | 0.0 | 2026 |
| espn_cfb_coach_tendencies | cfbfastR-cfb-data | 73 | 2026-12-14T00:59 | 0.0 | 2026 |
| espn_cfb_percentiles | cfbfastR-cfb-data | 85 | 2026-12-14T00:59 | 0.0 | 2026 |
| espn_cfb_passing | cfbfastR-cfb-data | 85 | 2026-12-14T00:59 | 0.0 | 2026 |
| espn_cfb_team_summaries | cfbfastR-cfb-data | 85 | 2026-12-14T00:59 | 0.0 | 2026 |
| espn_cfb_rushing | cfbfastR-cfb-data | 85 | 2026-12-14T00:59 | 0.0 | 2026 |
| cfb_league_averages | cfbfastR-cfb-data | 73 | 2026-12-14T01:00 | 0.0 | 2026 |
| espn_cfb_receiving | cfbfastR-cfb-data | 85 | 2026-12-14T01:00 | 0.0 | 2026 |
| cfb_adjusted_breakdowns | cfbfastR-cfb-data | 73 | 2026-12-14T01:00 | 0.0 | 2026 |
| cfb_special_teams_phase | cfbfastR-cfb-data | 73 | 2026-12-14T01:00 | 0.0 | 2026 |
| cfb_rolling_windows | cfbfastR-cfb-data | 73 | 2026-12-14T01:01 | 0.0 | 2026 |
| cfb_team_adjustment_ledger | cfbfastR-cfb-data | 73 | 2026-12-14T01:01 | 0.0 | 2026 |
| cfb_ratings_weekly | cfbfastR-cfb-data | 73 | 2026-12-14T01:03 | 0.0 | 2026 |
| cfb_team_summaries_weekly | cfbfastR-cfb-data | 73 | 2026-12-14T01:04 | 0.0 | 2026 |
| cfb_returning_production | cfbfastR-cfb-data | 25 | 2026-12-14T01:05 | 0.0 | 2026 |
| cfb_ratings | cfbfastR-cfb-data | 74 | 2026-12-14T01:05 | 0.0 | 2026 |
| espn_cfb_model_pbp | cfbfastR-cfb-data | 177 | 2026-12-14T01:05 | 0.0 | 2026 |
| espn_cfb_adv_player_usage | cfbfastR-cfb-data | 73 | 2026-12-14T01:06 | 0.0 | 2026 |
| espn_cfb_adv_team_usage | cfbfastR-cfb-data | 73 | 2026-12-14T01:08 | 0.0 | 2026 |
| espn_cfb_adv_drive_scripting | cfbfastR-cfb-data | 73 | 2026-12-14T01:08 | 0.0 | 2026 |
| espn_cfb_usage_players | cfbfastR-cfb-data | 73 | 2026-12-14T01:08 | 0.0 | 2026 |
| espn_cfb_usage_teams | cfbfastR-cfb-data | 73 | 2026-12-14T01:10 | 0.0 | 2026 |
| espn_cfb_usage_drive_scripting | cfbfastR-cfb-data | 73 | 2026-12-14T01:10 | 0.0 | 2026 |
| espn_cfb_adv_st_kickers | cfbfastR-cfb-data | 73 | 2026-12-14T01:11 | 0.0 | 2026 |
| espn_cfb_adv_st_punters | cfbfastR-cfb-data | 73 | 2026-12-14T01:11 | 0.0 | 2026 |
| espn_cfb_adv_st_team | cfbfastR-cfb-data | 73 | 2026-12-14T01:12 | 0.0 | 2026 |
| nba_current_impact | hoopR-nba-stats-data | 65 | 2026-12-14T01:12 | 0.0 | 2027 |
| espn_cfb_usage_st_kickers | cfbfastR-cfb-data | 73 | 2026-12-14T01:12 | 0.0 | 2026 |
| espn_cfb_qa | cfbfastR-cfb-data | 96 | 2026-12-14T01:13 | 0.0 | 2026 |
| espn_cfb_usage_st_punters | cfbfastR-cfb-data | 73 | 2026-12-14T01:13 | 0.0 | 2026 |
| espn_cfb_usage_st_team | cfbfastR-cfb-data | 73 | 2026-12-14T01:14 | 0.0 | 2026 |

## Producers

One row per repo that publishes to `sportsdataverse-data` (config: `producers.json`). `data updated` and `through season` follow the play-by-play tags; `any tag updated` is the newest asset across all of the producer's tags. `idle` = out of season, never an alarm.

| repo | state | in season | data updated | any tag updated | through season | update workflows |
|---|---|---|---|---|---|---|
| [cfbfastR-cfb-data](https://github.com/sportsdataverse/cfbfastR-cfb-data) | fresh | yes | 2026-12-14 | 2026-12-14 | 2026 | `daily_cfb.yml` success 2026-09-29<br>`cfb_ratings_cron.yml` success 2026-12-11<br>`cfb_fpi_weekly.yml` success 2026-12-13<br>`cfb_recruiting_proj_cron.yml` failure 2026-12-05<br>`cfb_model_pipeline.yml` success 2026-11-04<br>`espn_daily_snapshots.yml` success 2026-12-13 |
| [cfbfastR-data](https://github.com/sportsdataverse/cfbfastR-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2026 | `daily_cfb.yml` success 2026-12-13 |
| [ncaa-mfb-football-data](https://github.com/sportsdataverse/ncaa-mfb-football-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2026 | `daily_ncaa_mfb_data.yml` success 2026-12-13 |
| [nfl-data](https://github.com/sportsdataverse/nfl-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2026 | `espn_nfl_cron.yml` success 2026-12-13<br>`nfl_pbp_cron.yml` success 2026-12-13<br>`nfl_ratings_weekly.yml` success 2026-12-11<br>`nfl_rosters_players_cron.yml` success 2026-12-13<br>`nfl_model_pipeline.yml` success 2026-11-04 |
| [nfl-ngs-data](https://github.com/sportsdataverse/nfl-ngs-data) | fresh | yes | 2026-12-12 | 2026-12-12 | 2026 | `daily_ngs.yml` success 2026-12-13 |
| [hoopR-mbb-data](https://github.com/sportsdataverse/hoopR-mbb-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2027 | `daily_mbb.yml` success 2026-12-13<br>`mbb_models_cron.yml` success 2026-12-13 |
| [ncaa-mbb-hoops-data](https://github.com/sportsdataverse/ncaa-mbb-hoops-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2027 | `ncaa_mbb_models.yml` success 2026-11-04 |
| [hoopR-nba-data](https://github.com/sportsdataverse/hoopR-nba-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2027 | `daily_nba.yml` success 2026-12-13 |
| [hoopR-nba-stats-data](https://github.com/sportsdataverse/hoopR-nba-stats-data) | fresh | yes | 2026-12-13 | 2026-12-14 | 2027 | `daily_nba_stats.yml` success 2026-12-13<br>`nba_models.yml` failure 2026-11-04<br>`annual_nba_stats_draft.yml` success 2026-10-12 |
| [wehoop-wbb-data](https://github.com/sportsdataverse/wehoop-wbb-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2027 | `daily_wbb.yml` success 2026-12-13<br>`weekly_wbb.yml` success 2026-12-13<br>`wbb_models_cron.yml` success 2026-12-13 |
| [ncaa-wbb-hoops-data](https://github.com/sportsdataverse/ncaa-wbb-hoops-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2027 | `ncaa_wbb_models.yml` no runs |
| [wehoop-wnba-data](https://github.com/sportsdataverse/wehoop-wnba-data) | idle | no | 2026-12-12 | 2026-12-13 | 2026 | `daily_wnba.yml` success 2026-12-13<br>`weekly_wnba.yml` success 2026-12-13<br>`annual_wnba_draft.yml` success 2026-05-30 |
| [wehoop-wnba-stats-data](https://github.com/sportsdataverse/wehoop-wnba-stats-data) | idle | no | 2026-12-11 | 2026-12-13 | 2026 | `daily_wnba_stats.yml` success 2026-12-13<br>`wnba_models.yml` no runs<br>`annual_wnba_stats_draft.yml` success 2026-05-30 |
| [fastRhockey-nhl-data](https://github.com/sportsdataverse/fastRhockey-nhl-data) | fresh | yes | 2026-12-13 | 2026-12-13 | 2027 | `daily_nhl_python.yml` disabled 2026-07-22<br>`nhl_model_pipeline.yml` failure 2026-11-12 |
| [fastRhockey-pwhl-data](https://github.com/sportsdataverse/fastRhockey-pwhl-data) | fresh | yes | 2026-12-14 | 2026-12-14 | 2027 | `daily_pwhl_python.yml` success 2026-12-14<br>`pwhl_xg_cron.yml` success 2026-12-13 |
| [baseballr-data](https://github.com/sportsdataverse/baseballr-data) | idle | no | 2026-12-05 | 2026-12-12 | 2026 | `mlb_models_cron.yml` success 2026-12-12 |
| [sdv-reference-data](https://github.com/sportsdataverse/sdv-reference-data) | fresh | yes | 2026-11-30 | 2026-11-30 | 2027 | — |

## Red default-branch workflows

| repo | workflow | conclusion | last run | age (d) |
|---|---|---|---|---|
| BillPetti/baseballr | R-CMD-check | failure | [run](https://github.com/BillPetti/baseballr/actions/runs/48939284884) | 1.8 |
| saiemgilani/game-on-paper-app | flag-evidence | cancelled | [run](https://github.com/saiemgilani/game-on-paper-app/actions/runs/49177975592) | 0.1 |
| saiemgilani/game-on-paper-app | test | failure | [run](https://github.com/saiemgilani/game-on-paper-app/actions/runs/49178196468) | 0.1 |
| sportsdataverse/cfb4th | R-hub | cancelled | [run](https://github.com/sportsdataverse/cfb4th/actions/runs/48930489645) | 1.9 |
| sportsdataverse/cfbfastR | R-hub | cancelled | [run](https://github.com/sportsdataverse/cfbfastR/actions/runs/48926919845) | 1.9 |
| sportsdataverse/cfbfastR-cfb-data | CFB Recruiting Projections | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-data/actions/runs/47561247014) | 8.2 |
| sportsdataverse/cfbfastR-cfb-data | tests | cancelled | [run](https://github.com/sportsdataverse/cfbfastR-cfb-data/actions/runs/49190428145) | 0.0 |
| sportsdataverse/cfbfastR-cfb-raw | Scrape CFB Raw Data | cancelled | [run](https://github.com/sportsdataverse/cfbfastR-cfb-raw/actions/runs/33256748632) | 106.5 |
| sportsdataverse/cfbfastR-cfb-raw | orphan-scripts | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-raw/actions/runs/49068313107) | 0.9 |
| sportsdataverse/fastRhockey | R-hub | cancelled | [run](https://github.com/sportsdataverse/fastRhockey/actions/runs/48912954703) | 2.0 |
| sportsdataverse/fastRhockey | urlchecker | failure | [run](https://github.com/sportsdataverse/fastRhockey/actions/runs/46870955914) | 11.6 |
| sportsdataverse/fastRhockey-nhl-data | NHL xG Model Pipeline | failure | [run](https://github.com/sportsdataverse/fastRhockey-nhl-data/actions/runs/43147042866) | 31.9 |
| sportsdataverse/hoopR | api-sync | failure | [run](https://github.com/sportsdataverse/hoopR/actions/runs/49056993436) | 0.9 |
| sportsdataverse/hoopR-nba-stats-data | NBA Model Datasets | failure | [run](https://github.com/sportsdataverse/hoopR-nba-stats-data/actions/runs/41791350576) | 39.7 |
| sportsdataverse/hoopR-nba-stats-data | orphan-scripts | failure | [run](https://github.com/sportsdataverse/hoopR-nba-stats-data/actions/runs/49166700666) | 0.2 |
| sportsdataverse/ncaa-wbb-hoops-raw | orphan-scripts | failure | [run](https://github.com/sportsdataverse/ncaa-wbb-hoops-raw/actions/runs/48698567884) | 2.9 |
| sportsdataverse/sdvmodels | pkgdown | cancelled | [run](https://github.com/sportsdataverse/sdvmodels/actions/runs/45522579185) | 19.0 |
| sportsdataverse/sdvmodels | test-coverage | cancelled | [run](https://github.com/sportsdataverse/sdvmodels/actions/runs/45522578899) | 19.0 |
| sportsdataverse/sportsdataverse-R | pkgdown | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-R/actions/runs/45522610199) | 19.0 |
| sportsdataverse/sportsdataverse-R | test-coverage | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-R/actions/runs/45522610121) | 19.0 |
| sportsdataverse/sportsdataverse-py | docs-deploy | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/49175923486) | 0.1 |
| sportsdataverse/sportsdataverse-py | live tests | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/46370696734) | 13.8 |
| sportsdataverse/sportsdataverse-py | live-tests-cron | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/49047773350) | 1.0 |
| sportsdataverse/sportsdataverse-py | quality | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/49177966353) | 0.1 |
| sportsdataverse/sportsdataverse-py | tests | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/49175923538) | 0.1 |
| sportsdataverse/sportypy | docs-deploy | cancelled | [run](https://github.com/sportsdataverse/sportypy/actions/runs/47776001526) | 6.7 |
| sportsdataverse/wehoop-wnba-data | Weekly R/Python Output Parity | failure | [run](https://github.com/sportsdataverse/wehoop-wnba-data/actions/runs/47931281245) | 6.1 |

## Open PRs (most idle first)

| repo | PR | author | age (d) | idle (d) | draft |
|---|---|---|---|---|---|
| sportsdataverse/sportyR | [#42](https://github.com/sportsdataverse/sportyR/pull/42) first push - bwf specification for badminton court | AimanFariz | 567.9 | 52.7 |  |
| BillPetti/baseballr | [#460](https://github.com/BillPetti/baseballr/pull/460) docs: show how to count tracked Statcast pitches per game | mgranados1525 | 9.2 | 8.7 |  |
| saiemgilani/game-on-paper-app | [#597](https://github.com/saiemgilani/game-on-paper-app/pull/597) feat(basketball): publish the NBA and the NBA Cup page (owner go requi | saiemgilani | 11.5 | 8.6 |  |
| saiemgilani/game-on-paper-app | [#596](https://github.com/saiemgilani/game-on-paper-app/pull/596) feat(basketball): promote the 31 batch 1 section flags (owner go requi | saiemgilani | 11.6 | 8.6 |  |
| saiemgilani/game-on-paper-app | [#595](https://github.com/saiemgilani/game-on-paper-app/pull/595) feat(basketball): make the four basketball leagues public (owner go re | saiemgilani | 11.6 | 8.6 |  |
| sportsdataverse/sportypy | [#13](https://github.com/sportsdataverse/sportypy/pull/13) fix: boundary filtering for constrained statistical plots | bensynapse | 91.4 | 6.7 |  |
| sportsdataverse/sportsdataverse-js | [#150](https://github.com/sportsdataverse/sportsdataverse-js/pull/150) chore(vendor): sync sdv-py codegen YAML to cb6002c6a3 | github-actions[bot] | 5.9 | 5.9 |  |
| sportsdataverse/sdvplot | [#194](https://github.com/sportsdataverse/sdvplot/pull/194) docs(tutorials): weekly refresh of executed notebook pages and home fi | github-actions[bot] | 5.9 | 5.9 |  |
| sportsdataverse/sdvplot | [#196](https://github.com/sportsdataverse/sdvplot/pull/196) build(deps): bump the python-deps group across 1 directory with 4 upda | dependabot[bot] | 2.8 | 2.8 |  |
| sportsdataverse/sdvplot | [#192](https://github.com/sportsdataverse/sdvplot/pull/192) build(deps): bump the actions group across 1 directory with 2 updates | dependabot[bot] | 6.2 | 2.8 |  |
| saiemgilani/game-on-paper-app | [#786](https://github.com/saiemgilani/game-on-paper-app/pull/786) feat(flags): promote nfl-turnover-luck and nfl-situational to on [held | saiemgilani | 1.9 | 1.9 | y |
| saiemgilani/game-on-paper-app | [#599](https://github.com/saiemgilani/game-on-paper-app/pull/599) docs(changelog): football batch 3 and the basketball launch (DRAFT, me | saiemgilani | 11.1 | 1.9 | y |
| sportsdataverse/sportsdataverse-py | [#1649](https://github.com/sportsdataverse/sportsdataverse-py/pull/1649) fix(basketball): drop the NBA Cup and WNBA Commissioner's Cup finals f | saiemgilani | 0.9 | 0.6 |  |
| saiemgilani/game-on-paper-app | [#835](https://github.com/saiemgilani/game-on-paper-app/pull/835) build(deps): bump the npm-minor-and-patch group in /astro with 12 upda | dependabot[bot] | 0.4 | 0.4 |  |
| saiemgilani/game-on-paper-app | [#834](https://github.com/saiemgilani/game-on-paper-app/pull/834) build(deps): update sentry-sdk[flask] requirement from >=3.0.2 to >=3. | dependabot[bot] | 0.4 | 0.4 |  |
| saiemgilani/game-on-paper-app | [#833](https://github.com/saiemgilani/game-on-paper-app/pull/833) build(deps): update psycopg[binary] requirement from >=3.3.9 to >=3.3. | dependabot[bot] | 0.4 | 0.4 |  |
| saiemgilani/game-on-paper-app | [#846](https://github.com/saiemgilani/game-on-paper-app/pull/846) fix(logos): NFL and NBA light logos use ESPN's abbreviation files (Tit | saiemgilani | 0.1 | 0.1 |  |
| sportsdataverse/ncaa-mfb-football-data | [#16](https://github.com/sportsdataverse/ncaa-mfb-football-data/pull/16) build(deps): lock sportsdataverse a497d2f (overtime drive EP, NCAA EP/ | saiemgilani | 0.0 | 0.0 |  |
| saiemgilani/game-on-paper-app | [#847](https://github.com/saiemgilani/game-on-paper-app/pull/847) fix(scoreboard): state the two-score margin in the close-late border l | saiemgilani | 0.0 | 0.0 |  |

## Open issues

Stale = unassigned with no update for at least 7 days.

| repo | open issues | stale unassigned |
|---|---|---|
| sportsdataverse/sportsdataverse-py | 13 | 8 |
| BillPetti/baseballr | 6 | 6 |
| sportsdataverse/sportyR | 5 | 5 |
| sportsdataverse/sportsdataverse-data | 10 | 5 |
| sportsdataverse/hoopR-nba-data | 7 | 5 |
| sportsdataverse/wehoop-wnba-data | 4 | 4 |
| sportsdataverse/wehoop-wbb-data | 4 | 4 |
| sportsdataverse/cfbfastR-cfb-data | 9 | 4 |
| sportsdataverse/hoopR-mbb-data | 3 | 3 |
| sportsdataverse/hoopR-nba-stats-data | 4 | 3 |
| sportsdataverse/fastRhockey-nhl-data | 5 | 3 |
| sportsdataverse/hoopR | 2 | 2 |
| sportsdataverse/sportsdataverse-js | 2 | 2 |
| sportsdataverse/cfbfastR | 2 | 2 |
| sportsdataverse/.github | 5 | 2 |
| sportsdataverse/softballR | 2 | 2 |
| sportsdataverse/wehoop-wnba-stats-data | 2 | 2 |
| sportsdataverse/nfl-data | 2 | 2 |
| sportsdataverse/cfbfastR-data | 1 | 1 |
| sportsdataverse/sportsdataverse-R | 1 | 1 |
| sportsdataverse/cfb4th | 1 | 1 |
| sportsdataverse/fastRhockey | 1 | 1 |
| sportsdataverse/sportypy | 1 | 1 |
| sportsdataverse/baseballr-data | 1 | 1 |
| sportsdataverse/softballR-data | 1 | 1 |
| sportsdataverse/sdvmodels | 1 | 1 |
| sportsdataverse/hoopR-nba-stats-raw | 2 | 1 |
| sportsdataverse/ncaa-wbb-hoops-data | 1 | 1 |
| sportsdataverse/ncaa-mbb-hoops-data | 2 | 1 |
| sportsdataverse/ncaa-mfb-football-data | 1 | 1 |
| sportsdataverse/sdvplot-js | 1 | 1 |
| sportsdataverse/sdv-reference-data | 1 | 0 |
| sportsdataverse/sdvplot | 1 | 0 |
| saiemgilani/game-on-paper-app | 3 | 0 |

## Release-asset freshness (data producers)

| repo | latest tag | releases | newest asset | age (d) | last push (d) |
|---|---|---|---|---|---|
| sportsdataverse/hoopR-nba-stats-raw | nba-stats-raw-json | 1 | 2026-10-11T15:55 | 63.4 | 0.5 |
| sportsdataverse/wehoop-wnba-stats-raw | wnba-stats-raw-json | 1 | 2026-07-29T21:35 | 137.2 | 0.7 |
| sportsdataverse/amf-location-data | amf_tracking_parquet | 2 | 2024-11-18T08:20 | 755.7 | 2.9 |
| sportsdataverse/sportsdataverse-data | wnba_shot_value | 426 | 2026-12-14T01:14 | 0.0 | 0.1 |
| sportsdataverse/cfbfastR-cfb-data | espn_cfb_team_box | 19 |  | None | 0.0 |

## Package repos — latest release

| repo | latest tag | published | last push (d) |
|---|---|---|---|
| BillPetti/baseballr | v2.0.0 | 2026-08-27 | 2.5 |
| sportsdataverse/cfb4th | model_archive | 2026-10-09 | 0.1 |
| sportsdataverse/cfbfastR | v3.0.0 | 2026-08-27 | 0.1 |
| sportsdataverse/cfbseedR | v0.3.0 | 2026-11-30 | 0.1 |
| sportsdataverse/fastRhockey | v1.0.0 | 2026-08-27 | 0.3 |
| sportsdataverse/hoopR | v3.1.0 | 2026-08-27 | 0.1 |
| sportsdataverse/oddsapiR | v1.0.1 | 2026-08-28 | 0.1 |
| sportsdataverse/sdv-data-api | api-v1.0.0 | 2026-12-12 | 2.0 |
| sportsdataverse/sdvplot | v0.3.0 | 2026-12-07 | 0.1 |
| sportsdataverse/sdvplot-js | @sportsdataverse/sporty@0.3.0 | 2026-12-07 | 0.2 |
| sportsdataverse/sdvplotR | sdvplotr_infrastructure | 2026-09-26 | 0.1 |
| sportsdataverse/sportsdataverse-js | v4.0.0 | 2026-10-09 | 0.1 |
| sportsdataverse/sportsdataverse-py | v0.2.0 | 2026-12-11 | 0.0 |
| sportsdataverse/sportyR | v2.4.6 | 2026-11-30 | 0.1 |
| sportsdataverse/sportypy | v1.3.0 | 2026-12-07 | 0.1 |
| sportsdataverse/wehoop | v3.0.0 | 2026-08-27 | 0.2 |

## Unmapped release tags

10 `sportsdataverse/sportsdataverse-data` tags have no producer in `producers.json` (unattributed on purpose until the publishing code is found; never guessed).

- `phf_pbp`
- `phf_player_boxscores`
- `phf_schedules`
- `phf_team_boxscores`
- `ncaa_mhockey_groups`
- `ncaa_whockey_groups`
- `ncaa_softball_crosswalk`
- `soccer_transfermarkt`
- `venues`
- `nhl_xg_models`

## Warnings

Config and collection problems found by this run.

- none

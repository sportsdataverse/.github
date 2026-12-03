# SportsDataverse ecosystem status

_80 public repos · generated 2026-12-03T11:54Z by `.github/workflows/ecosystem-status.yml` · machine-readable twins: `ecosystem.json`, `summary.json` · badges: `badges/`._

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

393 tags on `sportsdataverse/sportsdataverse-data`, stalest first (tags with no assets last). `producer` comes from `producers.json`; `through season` is the newest season year in the tag's asset names (SDV end-year convention).

| tag | producer | assets | newest asset | age (d) | through season |
|---|---|---|---|---|---|
| pwhl_rosters | fastRhockey-pwhl-data | 13 | 2026-07-18T12:39 | 138.0 | 2026 |
| pwhl_schedules | fastRhockey-pwhl-data | 19 | 2026-07-18T12:39 | 138.0 | 2026 |
| cfb_recruiting_proj | cfbfastR-cfb-data | 11 | 2026-08-06T08:07 | 119.2 | 2025 |
| ncaa_mbb_rapm_within_team | ncaa-mbb-hoops-data | 55 | 2026-08-24T02:01 | 101.4 | 2026 |
| ncaa_wbb_rapm_within_team | ncaa-wbb-hoops-data | 55 | 2026-08-24T02:04 | 101.4 | 2026 |
| ncaa_wbb_rapm | ncaa-wbb-hoops-data | 52 | 2026-08-24T08:32 | 101.1 | 2026 |
| ncaa_mbb_rapm | ncaa-mbb-hoops-data | 52 | 2026-08-24T08:32 | 101.1 | 2026 |
| cfb_team_info | cfbfastR-cfb-data | 52 | 2026-08-27T11:01 | 98.0 | 2026 |
| espn_cfb_teams | cfbfastR-cfb-data | 78 | 2026-08-27T11:09 | 98.0 | 2026 |
| nfl_4th_down_models | nfl-data | 6 | 2026-09-02T18:28 | 91.7 |  |
| phf_pbp |  | 7 | 2026-09-02T18:29 | 91.7 | 2023 |
| phf_player_boxscores |  | 10 | 2026-09-02T18:29 | 91.7 | 2023 |
| phf_schedules |  | 10 | 2026-09-02T18:29 | 91.7 | 2023 |
| phf_team_boxscores |  | 10 | 2026-09-02T18:29 | 91.7 | 2023 |
| espn_cfb_model_artifacts | cfbfastR-cfb-data | 29 | 2026-09-30T14:03 | 63.9 |  |
| pwhl_pbp | fastRhockey-pwhl-data | 14 | 2026-10-08T13:28 | 55.9 | 2026 |
| pwhl_shifts | fastRhockey-pwhl-data | 13 | 2026-10-08T13:28 | 55.9 | 2026 |
| pwhl_skater_boxscores | fastRhockey-pwhl-data | 13 | 2026-10-08T13:28 | 55.9 | 2026 |
| pwhl_goalie_boxscores | fastRhockey-pwhl-data | 13 | 2026-10-08T13:28 | 55.9 | 2026 |
| pwhl_team_boxscores | fastRhockey-pwhl-data | 13 | 2026-10-08T13:28 | 55.9 | 2026 |
| pwhl_game_info | fastRhockey-pwhl-data | 13 | 2026-10-08T13:29 | 55.9 | 2026 |
| pwhl_game_rosters | fastRhockey-pwhl-data | 13 | 2026-10-08T13:29 | 55.9 | 2026 |
| pwhl_scoring_summary | fastRhockey-pwhl-data | 13 | 2026-10-08T13:29 | 55.9 | 2026 |
| pwhl_penalty_summary | fastRhockey-pwhl-data | 13 | 2026-10-08T13:29 | 55.9 | 2026 |
| pwhl_three_stars | fastRhockey-pwhl-data | 13 | 2026-10-08T13:29 | 55.9 | 2026 |
| pwhl_officials | fastRhockey-pwhl-data | 13 | 2026-10-08T13:30 | 55.9 | 2026 |
| pwhl_shots_by_period | fastRhockey-pwhl-data | 13 | 2026-10-08T13:30 | 55.9 | 2026 |
| pwhl_shootout | fastRhockey-pwhl-data | 7 | 2026-10-08T13:30 | 55.9 | 2026 |
| pwhl_player_boxscores | fastRhockey-pwhl-data | 13 | 2026-10-08T13:30 | 55.9 | 2026 |
| espn_nba_draft | hoopR-nba-data | 80 | 2026-10-11T11:57 | 53.0 | 2027 |
| wnba_stats_coaches | wehoop-wnba-stats-data | 92 | 2026-10-11T13:12 | 52.9 | 2026 |
| wnba_stats_draft | wehoop-wnba-stats-data | 95 | 2026-10-11T13:12 | 52.9 | 2026 |
| wnba_stats_standings | wehoop-wnba-stats-data | 8 | 2026-10-11T13:14 | 52.9 | 2026 |
| mlb_parks | sdv-reference-data | 2 | 2026-10-11T15:00 | 52.9 |  |
| nfl_ngs_teams | nfl-ngs-data | 33 | 2026-10-12T06:52 | 52.2 | 2026 |
| nba_stats_draft_combine | hoopR-nba-stats-data | 137 | 2026-10-18T14:16 | 45.9 | 2027 |
| wnba_stats_game_rosters | wehoop-wnba-stats-data | 95 | 2026-10-27T13:13 | 36.9 | 2026 |
| ncaa_mfb_teams | ncaa-mfb-football-data | 46 | 2026-10-27T17:13 | 36.8 | 2026 |
| ncaa_mfb_rosters | ncaa-mfb-football-data | 46 | 2026-10-27T17:13 | 36.8 | 2026 |
| nfl_model_pbp_backup_rev7_20261027 | nfl-data | 14 | 2026-10-27T18:09 | 36.7 |  |
| mlb_pbp | baseballr-data | 121 | 2026-10-29T12:33 | 35.0 | 2026 |
| mlb_pitches | baseballr-data | 121 | 2026-10-29T12:34 | 35.0 | 2026 |
| mlb_runners | baseballr-data | 121 | 2026-10-29T12:35 | 35.0 | 2026 |
| mlb_schedules | baseballr-data | 121 | 2026-10-29T12:35 | 35.0 | 2026 |
| wnba_stats_lineups | wehoop-wnba-stats-data | 8 | 2026-10-31T13:13 | 32.9 | 2026 |
| wnba_stats_metric_curves | wehoop-wnba-stats-data | 93 | 2026-10-31T13:13 | 32.9 | 2026 |
| wnba_stats_officials | wehoop-wnba-stats-data | 74 | 2026-10-31T13:13 | 32.9 | 2026 |
| wnba_stats_player_boxscores | wehoop-wnba-stats-data | 8 | 2026-10-31T13:14 | 32.9 | 2026 |
| wnba_stats_player_game_logs | wehoop-wnba-stats-data | 95 | 2026-10-31T13:14 | 32.9 | 2026 |
| wnba_stats_player_season_stats | wehoop-wnba-stats-data | 8 | 2026-10-31T13:14 | 32.9 | 2026 |
| wnba_stats_rolling_windows | wehoop-wnba-stats-data | 93 | 2026-10-31T13:14 | 32.9 | 2026 |
| wnba_stats_rosters | wehoop-wnba-stats-data | 95 | 2026-10-31T13:15 | 32.9 | 2026 |
| wnba_stats_shots | wehoop-wnba-stats-data | 95 | 2026-10-31T13:15 | 32.9 | 2026 |
| wnba_stats_team_boxscores | wehoop-wnba-stats-data | 8 | 2026-10-31T13:15 | 32.9 | 2026 |
| wnba_stats_team_season_stats | wehoop-wnba-stats-data | 8 | 2026-10-31T13:16 | 32.9 | 2026 |
| wnba_stats_schedules | wehoop-wnba-stats-data | 105 | 2026-10-31T14:01 | 32.9 | 2026 |
| wnba_stats_pbp | wehoop-wnba-stats-data | 99 | 2026-10-31T14:01 | 32.9 | 2026 |
| wnba_stats_game_lineups | wehoop-wnba-stats-data | 91 | 2026-10-31T14:01 | 32.9 | 2026 |
| wnba_stats_leaguedash | wehoop-wnba-stats-data | 771 | 2026-10-31T14:06 | 32.9 | 2026 |
| wnba_crosswalk | wehoop-wnba-data | 232 | 2026-10-31T15:15 | 32.9 | 2026 |
| mlb_hitting_models | baseballr-data | 110 | 2026-10-31T17:11 | 32.8 | 2026 |
| mlb_fielding_models | baseballr-data | 80 | 2026-10-31T17:12 | 32.8 | 2026 |
| mlb_pitching_models | baseballr-data | 113 | 2026-10-31T17:12 | 32.8 | 2026 |
| ncaa_mbb_team_ids | ncaa-mbb-hoops-data | 58 | 2026-11-01T12:46 | 32.0 | 2027 |
| ncaa_wbb_team_ids | ncaa-wbb-hoops-data | 58 | 2026-11-02T12:50 | 31.0 | 2027 |
| ncaa_mhockey_groups |  | 66 | 2026-11-03T00:16 | 30.5 | 2027 |
| ncaa_whockey_groups |  | 66 | 2026-11-03T00:16 | 30.5 | 2027 |
| mlb_groups | sdv-reference-data | 263 | 2026-11-03T11:20 | 30.0 | 2026 |
| wnba_groups | sdv-reference-data | 75 | 2026-11-03T11:38 | 30.0 | 2026 |
| ncaa_mbb_team_rosters | ncaa-mbb-hoops-data | 58 | 2026-11-04T02:47 | 29.4 | 2027 |
| ncaa_wbb_team_rosters | ncaa-wbb-hoops-data | 58 | 2026-11-04T02:49 | 29.4 | 2027 |
| nba_stats_draft | hoopR-nba-stats-data | 95 | 2026-11-08T14:06 | 24.9 | 2027 |
| wnba_stats_possessions | wehoop-wnba-stats-data | 91 | 2026-11-09T06:50 | 24.2 | 2026 |
| mlb_statcast | baseballr-data | 40 | 2026-11-09T13:37 | 23.9 | 2026 |
| wnba_player_impact | wehoop-wnba-stats-data | 186 | 2026-11-09T19:26 | 23.7 | 2026 |
| espn_wnba_schedules | wehoop-wnba-data | 100 | 2026-11-13T10:18 | 20.1 | 2026 |
| espn_wnba_shots | wehoop-wnba-data | 80 | 2026-11-13T10:18 | 20.1 | 2026 |
| espn_wnba_standings | wehoop-wnba-data | 80 | 2026-11-13T10:19 | 20.1 | 2026 |
| espn_wnba_game_rosters | wehoop-wnba-data | 80 | 2026-11-13T10:19 | 20.1 | 2026 |
| espn_wnba_draft | wehoop-wnba-data | 32 | 2026-11-13T11:16 | 20.0 | 2026 |
| espn_wnba_team_season_stats | wehoop-wnba-data | 95 | 2026-11-13T12:56 | 20.0 | 2026 |
| espn_wnba_player_core | wehoop-wnba-data | 79 | 2026-11-13T13:16 | 19.9 | 2026 |
| wnba_stats_matchups | wehoop-wnba-stats-data | 45 | 2026-11-21T06:29 | 12.2 | 2026 |
| espn_wnba_officials | wehoop-wnba-data | 77 | 2026-11-22T15:03 | 10.9 | 2026 |
| ncaa_baseball_crosswalk | baseballr-data | 5 | 2026-11-25T19:57 | 7.7 |  |
| ncaa_softball_crosswalk |  | 5 | 2026-11-25T19:57 | 7.7 |  |
| ncaa_baseball_groups | sdv-reference-data | 42 | 2026-11-25T19:57 | 7.7 | 2026 |
| ncaa_softball_groups | sdv-reference-data | 98 | 2026-11-25T19:57 | 7.7 | 2026 |
| soccer_transfermarkt |  | 11 | 2026-11-27T05:07 | 6.3 |  |
| mlb_game_state | baseballr-data | 134 | 2026-11-27T05:42 | 6.3 | 2026 |
| ncaa_baseball_teams | baseballr-data | 52 | 2026-11-27T16:03 | 5.8 | 2026 |
| ncaa_baseball_schedules | baseballr-data | 64 | 2026-11-27T16:04 | 5.8 | 2026 |
| ncaa_baseball_rosters | baseballr-data | 52 | 2026-11-27T16:04 | 5.8 | 2026 |
| ncaa_baseball_pbp | baseballr-data | 56 | 2026-11-27T16:19 | 5.8 | 2026 |
| ncaa_baseball_linescore | baseballr-data | 49 | 2026-11-27T16:19 | 5.8 | 2026 |
| ncaa_baseball_team_stats | baseballr-data | 49 | 2026-11-27T16:20 | 5.8 | 2026 |
| ncaa_baseball_player_stats | baseballr-data | 49 | 2026-11-27T16:21 | 5.8 | 2026 |
| ncaa_baseball_situational_stats | baseballr-data | 49 | 2026-11-27T16:21 | 5.8 | 2026 |
| ncaa_baseball_games | baseballr-data | 49 | 2026-11-27T16:21 | 5.8 | 2026 |
| cfb_team_portal | cfbfastR-cfb-data | 14 | 2026-11-29T05:03 | 4.3 | 2026 |
| espn_cfb_player_box | cfbfastR-cfb-data | 95 | 2026-11-29T09:30 | 4.1 | 2026 |
| espn_wnba_rosters | wehoop-wnba-data | 14 | 2026-11-29T15:58 | 3.8 | 2026 |
| ncaa_mfb_pbp | ncaa-mfb-football-data | 46 | 2026-11-29T16:32 | 3.8 | 2026 |
| ncaa_mfb_pbp_cfbfastr | ncaa-mfb-football-data | 46 | 2026-11-29T16:32 | 3.8 | 2026 |
| ncaa_mfb_team_stats | ncaa-mfb-football-data | 46 | 2026-11-29T16:32 | 3.8 | 2026 |
| ncaa_mfb_player_stats | ncaa-mfb-football-data | 46 | 2026-11-29T16:32 | 3.8 | 2026 |
| ncaa_mfb_drives | ncaa-mfb-football-data | 46 | 2026-11-29T16:33 | 3.8 | 2026 |
| ncaa_mfb_officials | ncaa-mfb-football-data | 46 | 2026-11-29T16:33 | 3.8 | 2026 |
| ncaa_mfb_linescore | ncaa-mfb-football-data | 46 | 2026-11-29T16:33 | 3.8 | 2026 |
| cfb_groups | sdv-reference-data | 329 | 2026-11-30T14:37 | 2.9 | 2026 |
| mbb_groups | sdv-reference-data | 67 | 2026-11-30T14:37 | 2.9 | 2027 |
| nba_groups | sdv-reference-data | 129 | 2026-11-30T14:37 | 2.9 | 2027 |
| nfl_groups | sdv-reference-data | 129 | 2026-11-30T14:37 | 2.9 | 2026 |
| nhl_groups | sdv-reference-data | 229 | 2026-11-30T14:37 | 2.9 | 2027 |
| wbb_groups | sdv-reference-data | 67 | 2026-11-30T14:37 | 2.9 | 2027 |
| espn_wnba_pbp | wehoop-wnba-data | 79 | 2026-11-30T19:53 | 2.7 | 2026 |
| espn_wnba_team_boxscores | wehoop-wnba-data | 76 | 2026-11-30T19:54 | 2.7 | 2026 |
| espn_wnba_player_boxscores | wehoop-wnba-data | 79 | 2026-11-30T19:54 | 2.7 | 2026 |
| nba_stats_coaches | hoopR-nba-stats-data | 97 | 2026-11-30T19:55 | 2.7 | 2027 |
| espn_wnba_player_season_stats | wehoop-wnba-data | 95 | 2026-11-30T19:55 | 2.7 | 2026 |
| nhl_xg_models |  | 12 | 2026-11-30T20:17 | 2.7 |  |
| nfl_players | nfl-data | 5 | 2026-11-30T21:48 | 2.6 |  |
| nfl_espn_qbr | nfl-data | 6 | 2026-11-30T21:53 | 2.6 |  |
| cfb_fpi_weekly | cfbfastR-cfb-data | 70 | 2026-12-01T04:24 | 2.3 | 2026 |
| nfl_ngs_statboard_leaders | nfl-ngs-data | 27 | 2026-12-01T12:49 | 2.0 | 2026 |
| nfl_ngs_gamecenter_passers | nfl-ngs-data | 41 | 2026-12-01T12:51 | 2.0 | 2026 |
| nfl_ngs_gamecenter_rushers | nfl-ngs-data | 29 | 2026-12-01T12:51 | 2.0 | 2026 |
| nfl_ngs_gamecenter_receivers | nfl-ngs-data | 29 | 2026-12-01T12:51 | 2.0 | 2026 |
| nfl_ngs_gamecenter_pass_rushers | nfl-ngs-data | 27 | 2026-12-01T12:51 | 2.0 | 2026 |
| nfl_ngs_gamecenter_leaders | nfl-ngs-data | 27 | 2026-12-01T12:52 | 2.0 | 2026 |
| nfl_ngs_highlights | nfl-ngs-data | 23 | 2026-12-01T12:52 | 2.0 | 2026 |
| nfl_ngs_highlight_participation | nfl-ngs-data | 23 | 2026-12-01T12:56 | 2.0 | 2026 |
| nfl_ngs_highlight_events | nfl-ngs-data | 23 | 2026-12-01T13:00 | 2.0 | 2026 |
| nfl_ngs_highlight_tracking | nfl-ngs-data | 14 | 2026-12-01T13:01 | 2.0 | 2026 |
| espn_cfb_play_participants | cfbfastR-cfb-data | 55 | 2026-12-02T09:08 | 1.1 | 2026 |
| espn_cfb_adv_position_group_usage | cfbfastR-cfb-data | 43 | 2026-12-02T09:19 | 1.1 | 2026 |
| espn_cfb_adv_tackles | cfbfastR-cfb-data | 43 | 2026-12-02T09:19 | 1.1 | 2026 |
| espn_cfb_adv_position_group_tackles | cfbfastR-cfb-data | 43 | 2026-12-02T09:20 | 1.1 | 2026 |
| espn_cfb_usage_position_groups | cfbfastR-cfb-data | 43 | 2026-12-02T09:22 | 1.1 | 2026 |
| espn_cfb_usage_tackles | cfbfastR-cfb-data | 43 | 2026-12-02T09:22 | 1.1 | 2026 |
| espn_cfb_usage_position_group_tackles | cfbfastR-cfb-data | 43 | 2026-12-02T09:23 | 1.1 | 2026 |
| cfb_defense_vs_position | cfbfastR-cfb-data | 43 | 2026-12-02T09:34 | 1.1 | 2026 |
| mbb_ratings | hoopR-mbb-data | 27 | 2026-12-02T11:26 | 1.0 | 2027 |
| mbb_player_value | hoopR-mbb-data | 28 | 2026-12-02T11:27 | 1.0 | 2027 |
| wbb_ratings | wehoop-wbb-data | 24 | 2026-12-02T11:27 | 1.0 | 2027 |
| wbb_player_value | wehoop-wbb-data | 20 | 2026-12-02T11:28 | 1.0 | 2027 |
| espn_cfb_injuries | cfbfastR-cfb-data | 3 | 2026-12-02T11:38 | 1.0 | 2026 |
| espn_mlb_injuries | cfbfastR-cfb-data | 3 | 2026-12-02T11:38 | 1.0 | 2026 |
| espn_nba_injuries | cfbfastR-cfb-data | 3 | 2026-12-02T11:38 | 1.0 | 2027 |
| espn_nfl_injuries | cfbfastR-cfb-data | 3 | 2026-12-02T11:38 | 1.0 | 2026 |
| espn_nhl_injuries | cfbfastR-cfb-data | 4 | 2026-12-02T11:38 | 1.0 | 2027 |
| espn_wnba_injuries | cfbfastR-cfb-data | 3 | 2026-12-02T11:38 | 1.0 | 2026 |
| espn_mlb_depthcharts | cfbfastR-cfb-data | 3 | 2026-12-02T11:41 | 1.0 | 2026 |
| espn_nba_depthcharts | cfbfastR-cfb-data | 3 | 2026-12-02T11:41 | 1.0 | 2027 |
| espn_nfl_depthcharts | cfbfastR-cfb-data | 3 | 2026-12-02T11:41 | 1.0 | 2026 |
| pwhl_xg_pbp | fastRhockey-pwhl-data | 14 | 2026-12-02T12:03 | 1.0 | 2026 |
| nfl_ratings_weekly | nfl-data | 32 | 2026-12-02T12:03 | 1.0 | 2026 |
| cfb_poll_analytics | cfbfastR-cfb-data | 73 | 2026-12-02T12:04 | 1.0 | 2026 |
| cfb_poll_week_summary | cfbfastR-cfb-data | 73 | 2026-12-02T12:05 | 1.0 | 2026 |
| espn_mens_college_basketball_player_core | hoopR-mbb-data | 79 | 2026-12-02T12:05 | 1.0 | 2027 |
| ncaa_mbb_schedule | ncaa-mbb-hoops-data | 58 | 2026-12-02T12:31 | 1.0 | 2027 |
| ncaa_mbb_rosters | ncaa-mbb-hoops-data | 58 | 2026-12-02T12:32 | 1.0 | 2027 |
| ncaa_mbb_pbp | ncaa-mbb-hoops-data | 58 | 2026-12-02T12:34 | 1.0 | 2027 |
| ncaa_mbb_player_box | ncaa-mbb-hoops-data | 58 | 2026-12-02T12:35 | 1.0 | 2027 |
| ncaa_mbb_team_box | ncaa-mbb-hoops-data | 58 | 2026-12-02T12:36 | 1.0 | 2027 |
| ncaa_mbb_lineups | ncaa-mbb-hoops-data | 58 | 2026-12-02T12:37 | 1.0 | 2027 |
| ncaa_mbb_matchup_stints | ncaa-mbb-hoops-data | 58 | 2026-12-02T12:39 | 1.0 | 2027 |
| ncaa_mbb_possessions | ncaa-mbb-hoops-data | 58 | 2026-12-02T12:40 | 1.0 | 2027 |
| ncaa_mbb_shots | ncaa-mbb-hoops-data | 31 | 2026-12-02T12:41 | 1.0 | 2027 |
| nfl_ngs_schedules | nfl-ngs-data | 41 | 2026-12-02T12:48 | 1.0 | 2026 |
| nfl_ngs_passing | nfl-ngs-data | 27 | 2026-12-02T12:48 | 1.0 | 2026 |
| nfl_ngs_rushing | nfl-ngs-data | 27 | 2026-12-02T12:49 | 1.0 | 2026 |
| nfl_ngs_receiving | nfl-ngs-data | 27 | 2026-12-02T12:49 | 1.0 | 2026 |
| nfl_ngs_leaders | nfl-ngs-data | 27 | 2026-12-02T12:49 | 1.0 | 2026 |
| ncaa_wbb_schedule | ncaa-wbb-hoops-data | 58 | 2026-12-02T12:51 | 1.0 | 2027 |
| ncaa_wbb_rosters | ncaa-wbb-hoops-data | 58 | 2026-12-02T12:52 | 1.0 | 2027 |
| ncaa_wbb_pbp | ncaa-wbb-hoops-data | 58 | 2026-12-02T12:54 | 1.0 | 2027 |
| ncaa_wbb_player_box | ncaa-wbb-hoops-data | 58 | 2026-12-02T12:55 | 1.0 | 2027 |
| ncaa_wbb_team_box | ncaa-wbb-hoops-data | 58 | 2026-12-02T12:56 | 1.0 | 2027 |
| ncaa_wbb_lineups | ncaa-wbb-hoops-data | 58 | 2026-12-02T12:57 | 1.0 | 2027 |
| ncaa_wbb_matchup_stints | ncaa-wbb-hoops-data | 58 | 2026-12-02T12:59 | 1.0 | 2027 |
| ncaa_wbb_possessions | ncaa-wbb-hoops-data | 58 | 2026-12-02T13:00 | 1.0 | 2027 |
| ncaa_wbb_shots | ncaa-wbb-hoops-data | 31 | 2026-12-02T13:01 | 1.0 | 2027 |
| espn_nba_pbp | hoopR-nba-data | 82 | 2026-12-02T13:01 | 1.0 | 2027 |
| espn_nba_team_boxscores | hoopR-nba-data | 106 | 2026-12-02T13:01 | 1.0 | 2027 |
| espn_nba_player_boxscores | hoopR-nba-data | 106 | 2026-12-02T13:02 | 1.0 | 2027 |
| espn_nba_player_core | hoopR-nba-data | 106 | 2026-12-02T13:02 | 1.0 | 2027 |
| espn_nba_schedules | hoopR-nba-data | 112 | 2026-12-02T13:03 | 1.0 | 2027 |
| espn_nba_shots | hoopR-nba-data | 83 | 2026-12-02T13:03 | 1.0 | 2027 |
| espn_nba_rosters | hoopR-nba-data | 14 | 2026-12-02T13:04 | 1.0 | 2027 |
| espn_nba_player_season_stats | hoopR-nba-data | 107 | 2026-12-02T13:04 | 1.0 | 2027 |
| espn_nba_team_season_stats | hoopR-nba-data | 107 | 2026-12-02T13:04 | 1.0 | 2027 |
| espn_nba_standings | hoopR-nba-data | 83 | 2026-12-02T13:05 | 1.0 | 2027 |
| espn_nba_game_rosters | hoopR-nba-data | 107 | 2026-12-02T13:05 | 1.0 | 2027 |
| espn_nba_officials | hoopR-nba-data | 107 | 2026-12-02T13:06 | 1.0 | 2027 |
| espn_cfb_adv_st_blocks | cfbfastR-cfb-data | 61 | 2026-12-02T14:37 | 0.9 | 2026 |
| espn_cfb_usage_st_blocks | cfbfastR-cfb-data | 61 | 2026-12-02T14:39 | 0.9 | 2026 |
| nba_stats_schedules | hoopR-nba-stats-data | 98 | 2026-12-02T15:16 | 0.9 | 2027 |
| nba_stats_leaguedash | hoopR-nba-stats-data | 871 | 2026-12-02T15:19 | 0.9 | 2027 |
| nba_stats_synergy | hoopR-nba-stats-data | 830 | 2026-12-02T15:20 | 0.9 | 2027 |
| nba_stats_matchups | hoopR-nba-stats-data | 78 | 2026-12-02T15:21 | 0.9 | 2027 |
| nba_stats_hustle | hoopR-nba-stats-data | 94 | 2026-12-02T15:21 | 0.9 | 2027 |
| espn_cfb_rosters | cfbfastR-cfb-data | 76 | 2026-12-02T15:56 | 0.8 | 2026 |
| nfl_team_summaries | nfl-data | 30 | 2026-12-02T15:58 | 0.8 | 2026 |
| nfl_passing | nfl-data | 30 | 2026-12-02T15:58 | 0.8 | 2026 |
| nfl_rushing | nfl-data | 30 | 2026-12-02T15:58 | 0.8 | 2026 |
| nfl_receiving | nfl-data | 30 | 2026-12-02T15:58 | 0.8 | 2026 |
| nfl_percentiles | nfl-data | 30 | 2026-12-02T15:58 | 0.8 | 2026 |
| nfl_player_percentiles | nfl-data | 30 | 2026-12-02T15:59 | 0.8 | 2026 |
| nfl_league_averages | nfl-data | 30 | 2026-12-02T15:59 | 0.8 | 2026 |
| nfl_team_opponent_splits | nfl-data | 30 | 2026-12-02T15:59 | 0.8 | 2026 |
| nfl_metric_curves | nfl-data | 32 | 2026-12-02T15:59 | 0.8 | 2026 |
| nfl_defense_vs_position | nfl-data | 32 | 2026-12-02T15:59 | 0.8 | 2026 |
| nfl_model_pbp | nfl-data | 38 | 2026-12-02T16:00 | 0.8 | 2026 |
| espn_cfb_team_box | cfbfastR-cfb-data | 95 | 2026-12-02T16:02 | 0.8 | 2026 |
| espn_cfb_drives | cfbfastR-cfb-data | 95 | 2026-12-02T16:02 | 0.8 | 2026 |
| espn_cfb_betting | cfbfastR-cfb-data | 95 | 2026-12-02T16:03 | 0.8 | 2026 |
| espn_cfb_game_rosters | cfbfastR-cfb-data | 95 | 2026-12-02T16:03 | 0.8 | 2026 |
| espn_nfl_coach_careers | nfl-data | 1 | 2026-12-02T16:03 | 0.8 |  |
| espn_cfb_schedules | cfbfastR-cfb-data | 95 | 2026-12-02T16:03 | 0.8 | 2026 |
| espn_cfb_linescores | cfbfastR-cfb-data | 95 | 2026-12-02T16:03 | 0.8 | 2026 |
| espn_cfb_power_index | cfbfastR-cfb-data | 81 | 2026-12-02T16:04 | 0.8 | 2026 |
| espn_cfb_adv_defensive | cfbfastR-cfb-data | 73 | 2026-12-02T16:05 | 0.8 | 2026 |
| espn_cfb_adv_turnover | cfbfastR-cfb-data | 73 | 2026-12-02T16:05 | 0.8 | 2026 |
| espn_cfb_adv_drives | cfbfastR-cfb-data | 73 | 2026-12-02T16:05 | 0.8 | 2026 |
| espn_cfb_adv_defensive_players | cfbfastR-cfb-data | 73 | 2026-12-02T16:05 | 0.8 | 2026 |
| espn_cfb_adv_specialists | cfbfastR-cfb-data | 73 | 2026-12-02T16:05 | 0.8 | 2026 |
| ncaa_mfb_schedule | ncaa-mfb-football-data | 46 | 2026-12-02T16:11 | 0.8 | 2026 |
| ncaa_mfb_qa | ncaa-mfb-football-data | 60 | 2026-12-02T16:11 | 0.8 | 2026 |
| nfl_rosters | nfl-data | 29 | 2026-12-02T16:18 | 0.8 | 2026 |
| nfl_player_stats | nfl-data | 5 | 2026-12-02T16:18 | 0.8 |  |
| nfl_team_stats | nfl-data | 5 | 2026-12-02T16:19 | 0.8 |  |
| espn_cfb_adv_team | cfbfastR-cfb-data | 73 | 2026-12-02T16:29 | 0.8 | 2026 |
| espn_cfb_adv_rushing | cfbfastR-cfb-data | 73 | 2026-12-02T16:29 | 0.8 | 2026 |
| espn_cfb_adv_receiving | cfbfastR-cfb-data | 73 | 2026-12-02T16:29 | 0.8 | 2026 |
| espn_cfb_adv_situational | cfbfastR-cfb-data | 73 | 2026-12-02T16:30 | 0.8 | 2026 |
| cfb_metric_curves | cfbfastR-cfb-data | 73 | 2026-12-02T16:30 | 0.8 | 2026 |
| espn_cfb_adv_player_usage | cfbfastR-cfb-data | 73 | 2026-12-02T16:33 | 0.8 | 2026 |
| espn_cfb_adv_team_usage | cfbfastR-cfb-data | 73 | 2026-12-02T16:34 | 0.8 | 2026 |
| espn_cfb_adv_drive_scripting | cfbfastR-cfb-data | 73 | 2026-12-02T16:34 | 0.8 | 2026 |
| espn_cfb_usage_players | cfbfastR-cfb-data | 73 | 2026-12-02T16:34 | 0.8 | 2026 |
| espn_cfb_usage_teams | cfbfastR-cfb-data | 73 | 2026-12-02T16:35 | 0.8 | 2026 |
| espn_cfb_usage_drive_scripting | cfbfastR-cfb-data | 73 | 2026-12-02T16:35 | 0.8 | 2026 |
| espn_cfb_adv_st_kickers | cfbfastR-cfb-data | 73 | 2026-12-02T16:36 | 0.8 | 2026 |
| espn_cfb_adv_st_punters | cfbfastR-cfb-data | 73 | 2026-12-02T16:36 | 0.8 | 2026 |
| espn_cfb_adv_st_returners | cfbfastR-cfb-data | 73 | 2026-12-02T16:36 | 0.8 | 2026 |
| espn_cfb_adv_st_team | cfbfastR-cfb-data | 73 | 2026-12-02T16:36 | 0.8 | 2026 |
| espn_cfb_usage_st_kickers | cfbfastR-cfb-data | 73 | 2026-12-02T16:37 | 0.8 | 2026 |
| espn_cfb_usage_st_punters | cfbfastR-cfb-data | 73 | 2026-12-02T16:37 | 0.8 | 2026 |
| espn_cfb_usage_st_returners | cfbfastR-cfb-data | 73 | 2026-12-02T16:37 | 0.8 | 2026 |
| espn_cfb_usage_st_team | cfbfastR-cfb-data | 73 | 2026-12-02T16:37 | 0.8 | 2026 |
| espn_cfb_percentiles | cfbfastR-cfb-data | 85 | 2026-12-02T16:38 | 0.8 | 2026 |
| cfb_special_teams_phase | cfbfastR-cfb-data | 73 | 2026-12-02T16:39 | 0.8 | 2026 |
| cfb_recruits | cfbfastR-cfb-data | 27 | 2026-12-02T16:41 | 0.8 | 2026 |
| nba_crosswalk | hoopR-nba-data | 241 | 2026-12-02T18:01 | 0.7 | 2027 |
| espn_cfb_model_pbp | cfbfastR-cfb-data | 177 | 2026-12-02T23:19 | 0.5 | 2026 |
| nba_stats_game_lineups | hoopR-nba-stats-data | 94 | 2026-12-03T00:10 | 0.5 | 2027 |
| espn_cfb_adv_passing | cfbfastR-cfb-data | 73 | 2026-12-03T00:13 | 0.5 | 2026 |
| espn_cfb_adv_team_gamelog | cfbfastR-cfb-data | 73 | 2026-12-03T00:22 | 0.5 | 2026 |
| cfb_team_opponent_splits | cfbfastR-cfb-data | 73 | 2026-12-03T00:23 | 0.5 | 2026 |
| nba_current_impact | hoopR-nba-stats-data | 65 | 2026-12-03T00:53 | 0.5 | 2027 |
| cfb_schedules | cfbfastR-cfb-data | 80 | 2026-12-03T01:04 | 0.5 | 2026 |
| cfb_rolling_windows | cfbfastR-cfb-data | 73 | 2026-12-03T01:08 | 0.4 | 2026 |
| nba_stats_possessions | hoopR-nba-stats-data | 94 | 2026-12-03T01:17 | 0.4 | 2027 |
| cfb_matchup_line | cfbfastR-cfb-data | 40 | 2026-12-03T01:28 | 0.4 | 2026 |
| espn_cfb_pbp | cfbfastR-cfb-data | 73 | 2026-12-03T02:16 | 0.4 | 2026 |
| nba_stats_pbp | hoopR-nba-stats-data | 94 | 2026-12-03T03:12 | 0.4 | 2027 |
| espn_cfb_team_tendencies | cfbfastR-cfb-data | 73 | 2026-12-03T04:10 | 0.3 | 2026 |
| cfbfastR_cfb_pbp | cfbfastR-data | 54 | 2026-12-03T04:17 | 0.3 | 2026 |
| espn_cfb_coach_tendencies | cfbfastR-cfb-data | 73 | 2026-12-03T04:20 | 0.3 | 2026 |
| cfb_team_summaries_weekly | cfbfastR-cfb-data | 73 | 2026-12-03T05:05 | 0.3 | 2026 |
| cfb_model_artifacts | cfbfastR-cfb-data | 31 | 2026-12-03T07:18 | 0.2 |  |
| nfl_model_artifacts | nfl-data | 31 | 2026-12-03T07:36 | 0.2 |  |
| nhl_pbp_full | fastRhockey-nhl-data | 58 | 2026-12-03T08:04 | 0.2 | 2027 |
| nhl_skater_boxscores | fastRhockey-nhl-data | 58 | 2026-12-03T08:04 | 0.2 | 2027 |
| nhl_goalie_boxscores | fastRhockey-nhl-data | 58 | 2026-12-03T08:04 | 0.2 | 2027 |
| nhl_team_boxscores | fastRhockey-nhl-data | 58 | 2026-12-03T08:04 | 0.2 | 2027 |
| nhl_game_info | fastRhockey-nhl-data | 58 | 2026-12-03T08:04 | 0.2 | 2027 |
| nhl_game_rosters | fastRhockey-nhl-data | 58 | 2026-12-03T08:05 | 0.2 | 2027 |
| nhl_shifts | fastRhockey-nhl-data | 58 | 2026-12-03T08:05 | 0.2 | 2027 |
| nhl_scoring | fastRhockey-nhl-data | 58 | 2026-12-03T08:05 | 0.2 | 2027 |
| nhl_penalties | fastRhockey-nhl-data | 58 | 2026-12-03T08:05 | 0.2 | 2027 |
| nhl_scratches | fastRhockey-nhl-data | 58 | 2026-12-03T08:05 | 0.2 | 2027 |
| nhl_linescore | fastRhockey-nhl-data | 58 | 2026-12-03T08:05 | 0.2 | 2027 |
| nhl_three_stars | fastRhockey-nhl-data | 58 | 2026-12-03T08:06 | 0.2 | 2027 |
| nhl_officials | fastRhockey-nhl-data | 58 | 2026-12-03T08:06 | 0.2 | 2027 |
| nhl_shots_by_period | fastRhockey-nhl-data | 58 | 2026-12-03T08:06 | 0.2 | 2027 |
| nhl_shootout | fastRhockey-nhl-data | 58 | 2026-12-03T08:06 | 0.2 | 2027 |
| nhl_pbp_lite | fastRhockey-nhl-data | 109 | 2026-12-03T08:06 | 0.2 | 2027 |
| nhl_player_boxscores | fastRhockey-nhl-data | 58 | 2026-12-03T08:06 | 0.2 | 2027 |
| nhl_rosters | fastRhockey-nhl-data | 58 | 2026-12-03T08:07 | 0.2 | 2027 |
| nhl_schedules | fastRhockey-nhl-data | 64 | 2026-12-03T08:07 | 0.2 | 2027 |
| nhl_pregame_snapshots | fastRhockey-nhl-data | 5 | 2026-12-03T08:07 | 0.2 | 2027 |
| nba_stats_game_matchups | hoopR-nba-stats-data | 34 | 2026-12-03T08:33 | 0.1 | 2027 |
| nba_stats_game_rosters | hoopR-nba-stats-data | 97 | 2026-12-03T08:34 | 0.1 | 2027 |
| nba_stats_injury_report | hoopR-nba-stats-data | 29 | 2026-12-03T08:34 | 0.1 | 2027 |
| nba_stats_lineups | hoopR-nba-stats-data | 64 | 2026-12-03T08:34 | 0.1 | 2027 |
| nba_stats_metric_curves | hoopR-nba-stats-data | 95 | 2026-12-03T08:34 | 0.1 | 2027 |
| nba_stats_officials | hoopR-nba-stats-data | 97 | 2026-12-03T08:34 | 0.1 | 2027 |
| nba_stats_player_boxscores | hoopR-nba-stats-data | 106 | 2026-12-03T08:35 | 0.1 | 2027 |
| nba_stats_player_game_logs | hoopR-nba-stats-data | 97 | 2026-12-03T08:35 | 0.1 | 2027 |
| nba_stats_player_season_stats | hoopR-nba-stats-data | 97 | 2026-12-03T08:35 | 0.1 | 2027 |
| nba_stats_rolling_windows | hoopR-nba-stats-data | 95 | 2026-12-03T08:35 | 0.1 | 2027 |
| nba_stats_rosters | hoopR-nba-stats-data | 97 | 2026-12-03T08:35 | 0.1 | 2027 |
| nba_stats_shots | hoopR-nba-stats-data | 97 | 2026-12-03T08:36 | 0.1 | 2027 |
| nba_stats_standings | hoopR-nba-stats-data | 97 | 2026-12-03T08:36 | 0.1 | 2027 |
| nba_stats_team_boxscores | hoopR-nba-stats-data | 106 | 2026-12-03T08:36 | 0.1 | 2027 |
| nba_stats_team_game_logs | hoopR-nba-stats-data | 97 | 2026-12-03T08:36 | 0.1 | 2027 |
| nba_stats_team_season_stats | hoopR-nba-stats-data | 97 | 2026-12-03T08:37 | 0.1 | 2027 |
| cfb_paper_index_games | cfbfastR-cfb-data | 73 | 2026-12-03T08:39 | 0.1 | 2026 |
| espn_mens_college_basketball_team_boxscores | hoopR-mbb-data | 79 | 2026-12-03T08:46 | 0.1 | 2027 |
| cfb_matchup_features | cfbfastR-cfb-data | 43 | 2026-12-03T08:46 | 0.1 | 2026 |
| espn_mens_college_basketball_player_boxscores | hoopR-mbb-data | 79 | 2026-12-03T08:46 | 0.1 | 2027 |
| espn_cfb_team_summaries | cfbfastR-cfb-data | 85 | 2026-12-03T08:49 | 0.1 | 2026 |
| espn_cfb_passing | cfbfastR-cfb-data | 85 | 2026-12-03T08:49 | 0.1 | 2026 |
| espn_cfb_rushing | cfbfastR-cfb-data | 85 | 2026-12-03T08:49 | 0.1 | 2026 |
| espn_cfb_receiving | cfbfastR-cfb-data | 85 | 2026-12-03T08:49 | 0.1 | 2026 |
| cfb_league_averages | cfbfastR-cfb-data | 73 | 2026-12-03T08:50 | 0.1 | 2026 |
| cfb_adjusted_breakdowns | cfbfastR-cfb-data | 73 | 2026-12-03T08:52 | 0.1 | 2026 |
| espn_mens_college_basketball_schedules | hoopR-mbb-data | 88 | 2026-12-03T08:56 | 0.1 | 2027 |
| espn_mens_college_basketball_shots | hoopR-mbb-data | 74 | 2026-12-03T08:57 | 0.1 | 2027 |
| espn_mens_college_basketball_rosters | hoopR-mbb-data | 14 | 2026-12-03T08:58 | 0.1 | 2027 |
| nba_player_impact | hoopR-nba-stats-data | 192 | 2026-12-03T09:00 | 0.1 | 2027 |
| cfb_team_adjustment_ledger | cfbfastR-cfb-data | 73 | 2026-12-03T09:05 | 0.1 | 2026 |
| cfb_ratings_weekly | cfbfastR-cfb-data | 73 | 2026-12-03T09:05 | 0.1 | 2026 |
| espn_womens_college_basketball_team_boxscores | wehoop-wbb-data | 76 | 2026-12-03T09:07 | 0.1 | 2027 |
| espn_mens_college_basketball_player_season_stats | hoopR-mbb-data | 80 | 2026-12-03T09:07 | 0.1 | 2027 |
| espn_womens_college_basketball_player_boxscores | wehoop-wbb-data | 76 | 2026-12-03T09:08 | 0.1 | 2027 |
| espn_mens_college_basketball_team_season_stats | hoopR-mbb-data | 80 | 2026-12-03T09:08 | 0.1 | 2027 |
| espn_mens_college_basketball_standings | hoopR-mbb-data | 80 | 2026-12-03T09:09 | 0.1 | 2027 |
| espn_womens_college_basketball_player_core | wehoop-wbb-data | 76 | 2026-12-03T09:09 | 0.1 | 2027 |
| espn_womens_college_basketball_schedules | wehoop-wbb-data | 91 | 2026-12-03T09:10 | 0.1 | 2027 |
| espn_womens_college_basketball_shots | wehoop-wbb-data | 77 | 2026-12-03T09:10 | 0.1 | 2027 |
| espn_mens_college_basketball_game_rosters | hoopR-mbb-data | 83 | 2026-12-03T09:11 | 0.1 | 2027 |
| espn_womens_college_basketball_rosters | wehoop-wbb-data | 11 | 2026-12-03T09:11 | 0.1 | 2027 |
| espn_mens_college_basketball_officials | hoopR-mbb-data | 77 | 2026-12-03T09:11 | 0.1 | 2027 |
| espn_womens_college_basketball_player_season_stats | wehoop-wbb-data | 59 | 2026-12-03T09:13 | 0.1 | 2027 |
| espn_womens_college_basketball_team_season_stats | wehoop-wbb-data | 58 | 2026-12-03T09:13 | 0.1 | 2027 |
| espn_womens_college_basketball_standings | wehoop-wbb-data | 86 | 2026-12-03T09:13 | 0.1 | 2027 |
| espn_womens_college_basketball_game_rosters | wehoop-wbb-data | 77 | 2026-12-03T09:14 | 0.1 | 2027 |
| mbb_crosswalk | hoopR-mbb-data | 223 | 2026-12-03T09:14 | 0.1 | 2027 |
| espn_womens_college_basketball_officials | wehoop-wbb-data | 47 | 2026-12-03T09:15 | 0.1 | 2027 |
| espn_mens_college_basketball_pbp | hoopR-mbb-data | 73 | 2026-12-03T09:16 | 0.1 | 2027 |
| wbb_crosswalk | wehoop-wbb-data | 175 | 2026-12-03T09:18 | 0.1 | 2027 |
| espn_womens_college_basketball_pbp | wehoop-wbb-data | 76 | 2026-12-03T09:20 | 0.1 | 2027 |
| espn_cfb_qa | cfbfastR-cfb-data | 96 | 2026-12-03T09:39 | 0.1 | 2026 |
| espn_cfb_coach_careers | cfbfastR-cfb-data | 7 | 2026-12-03T09:48 | 0.1 |  |
| cfb_crosswalk | cfbfastR-cfb-data | 59 | 2026-12-03T09:54 | 0.1 | 2026 |
| cfb_team_talent | cfbfastR-cfb-data | 25 | 2026-12-03T10:36 | 0.1 | 2026 |
| cfb_returning_production | cfbfastR-cfb-data | 25 | 2026-12-03T10:39 | 0.1 | 2026 |
| cfb_ratings | cfbfastR-cfb-data | 74 | 2026-12-03T10:46 | 0.0 | 2026 |
| espn_nfl_pbp | nfl-data | 26 | 2026-12-03T11:06 | 0.0 | 2026 |
| espn_nfl_qa | nfl-data | 51 | 2026-12-03T11:06 | 0.0 | 2026 |
| espn_nfl_team_box | nfl-data | 26 | 2026-12-03T11:07 | 0.0 | 2026 |
| espn_nfl_player_box | nfl-data | 26 | 2026-12-03T11:07 | 0.0 | 2026 |
| espn_nfl_adv_team | nfl-data | 26 | 2026-12-03T11:07 | 0.0 | 2026 |
| espn_nfl_adv_passing | nfl-data | 26 | 2026-12-03T11:07 | 0.0 | 2026 |
| espn_nfl_adv_rushing | nfl-data | 26 | 2026-12-03T11:07 | 0.0 | 2026 |
| espn_nfl_adv_receiving | nfl-data | 26 | 2026-12-03T11:07 | 0.0 | 2026 |
| espn_nfl_adv_defensive | nfl-data | 26 | 2026-12-03T11:07 | 0.0 | 2026 |
| espn_nfl_adv_turnover | nfl-data | 26 | 2026-12-03T11:08 | 0.0 | 2026 |
| espn_nfl_adv_drives | nfl-data | 26 | 2026-12-03T11:08 | 0.0 | 2026 |
| espn_nfl_adv_situational | nfl-data | 26 | 2026-12-03T11:08 | 0.0 | 2026 |
| espn_nfl_adv_defensive_players | nfl-data | 25 | 2026-12-03T11:08 | 0.0 | 2026 |
| espn_nfl_adv_specialists | nfl-data | 25 | 2026-12-03T11:08 | 0.0 | 2026 |
| espn_nfl_play_participants | nfl-data | 14 | 2026-12-03T11:08 | 0.0 | 2026 |
| espn_nfl_drives | nfl-data | 26 | 2026-12-03T11:08 | 0.0 | 2026 |
| espn_nfl_adv_player_usage | nfl-data | 25 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_position_group_usage | nfl-data | 14 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_tackles | nfl-data | 14 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_position_group_tackles | nfl-data | 14 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_team_usage | nfl-data | 26 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_drive_scripting | nfl-data | 26 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_st_kickers | nfl-data | 25 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_st_punters | nfl-data | 23 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_st_returners | nfl-data | 23 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_st_blocks | nfl-data | 21 | 2026-12-03T11:09 | 0.0 | 2026 |
| espn_nfl_adv_st_team | nfl-data | 26 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_players | nfl-data | 25 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_position_groups | nfl-data | 14 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_tackles | nfl-data | 14 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_position_group_tackles | nfl-data | 14 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_teams | nfl-data | 26 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_drive_scripting | nfl-data | 26 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_st_kickers | nfl-data | 25 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_st_punters | nfl-data | 23 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_st_returners | nfl-data | 23 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_st_blocks | nfl-data | 21 | 2026-12-03T11:10 | 0.0 | 2026 |
| espn_nfl_usage_st_team | nfl-data | 26 | 2026-12-03T11:11 | 0.0 | 2026 |
| espn_nfl_team_tendencies | nfl-data | 26 | 2026-12-03T11:11 | 0.0 | 2026 |
| espn_nfl_coach_tendencies | nfl-data | 26 | 2026-12-03T11:11 | 0.0 | 2026 |
| nfl_rolling_windows | nfl-data | 26 | 2026-12-03T11:11 | 0.0 | 2026 |
| nfl_paper_index_games | nfl-data | 29 | 2026-12-03T11:11 | 0.0 | 2026 |

## Producers

One row per repo that publishes to `sportsdataverse-data` (config: `producers.json`). `data updated` and `through season` follow the play-by-play tags; `any tag updated` is the newest asset across all of the producer's tags. `idle` = out of season, never an alarm.

| repo | state | in season | data updated | any tag updated | through season | update workflows |
|---|---|---|---|---|---|---|
| [cfbfastR-cfb-data](https://github.com/sportsdataverse/cfbfastR-cfb-data) | fresh | yes | 2026-12-03 | 2026-12-03 | 2026 | `daily_cfb.yml` success 2026-09-29<br>`cfb_ratings_cron.yml` failure 2026-12-02<br>`cfb_fpi_weekly.yml` success 2026-12-02<br>`cfb_recruiting_proj_cron.yml` failure 2026-08-05<br>`cfb_model_pipeline.yml` success 2026-11-04<br>`espn_daily_snapshots.yml` success 2026-12-02 |
| [cfbfastR-data](https://github.com/sportsdataverse/cfbfastR-data) | fresh | yes | 2026-12-03 | 2026-12-03 | 2026 | `daily_cfb.yml` success 2026-12-03 |
| [ncaa-mfb-football-data](https://github.com/sportsdataverse/ncaa-mfb-football-data) | fresh | yes | 2026-11-29 | 2026-12-02 | 2026 | `daily_ncaa_mfb_data.yml` success 2026-12-02 |
| [nfl-data](https://github.com/sportsdataverse/nfl-data) | fresh | yes | 2026-12-03 | 2026-12-03 | 2026 | `espn_nfl_cron.yml` success 2026-12-02<br>`nfl_pbp_cron.yml` success 2026-12-02<br>`nfl_ratings_weekly.yml` success 2026-12-02<br>`nfl_rosters_players_cron.yml` success 2026-12-02<br>`nfl_model_pipeline.yml` success 2026-11-04 |
| [nfl-ngs-data](https://github.com/sportsdataverse/nfl-ngs-data) | fresh | yes | 2026-12-02 | 2026-12-02 | 2026 | `daily_ngs.yml` success 2026-12-02 |
| [hoopR-mbb-data](https://github.com/sportsdataverse/hoopR-mbb-data) | fresh | yes | 2026-12-03 | 2026-12-03 | 2027 | `daily_mbb.yml` success 2026-12-03<br>`mbb_models_cron.yml` success 2026-12-02 |
| [ncaa-mbb-hoops-data](https://github.com/sportsdataverse/ncaa-mbb-hoops-data) | fresh | yes | 2026-12-02 | 2026-12-02 | 2027 | `ncaa_mbb_models.yml` success 2026-11-04 |
| [hoopR-nba-data](https://github.com/sportsdataverse/hoopR-nba-data) | fresh | yes | 2026-12-02 | 2026-12-02 | 2027 | `daily_nba.yml` success 2026-12-03 |
| [hoopR-nba-stats-data](https://github.com/sportsdataverse/hoopR-nba-stats-data) | fresh | yes | 2026-12-03 | 2026-12-03 | 2027 | `daily_nba_stats.yml` success 2026-12-03<br>`nba_models.yml` failure 2026-11-04<br>`annual_nba_stats_draft.yml` success 2026-10-12 |
| [wehoop-wbb-data](https://github.com/sportsdataverse/wehoop-wbb-data) | fresh | yes | 2026-12-03 | 2026-12-03 | 2027 | `daily_wbb.yml` success 2026-12-03<br>`weekly_wbb.yml` success 2026-11-29<br>`wbb_models_cron.yml` success 2026-12-02 |
| [ncaa-wbb-hoops-data](https://github.com/sportsdataverse/ncaa-wbb-hoops-data) | fresh | yes | 2026-12-02 | 2026-12-02 | 2027 | `ncaa_wbb_models.yml` no runs |
| [wehoop-wnba-data](https://github.com/sportsdataverse/wehoop-wnba-data) | idle | no | 2026-11-30 | 2026-11-30 | 2026 | `daily_wnba.yml` success 2026-12-03<br>`weekly_wnba.yml` success 2026-11-29<br>`annual_wnba_draft.yml` success 2026-05-30 |
| [wehoop-wnba-stats-data](https://github.com/sportsdataverse/wehoop-wnba-stats-data) | idle | no | 2026-10-31 | 2026-11-21 | 2026 | `daily_wnba_stats.yml` success 2026-11-30<br>`wnba_models.yml` no runs<br>`annual_wnba_stats_draft.yml` success 2026-05-30 |
| [fastRhockey-nhl-data](https://github.com/sportsdataverse/fastRhockey-nhl-data) | fresh | yes | 2026-12-03 | 2026-12-03 | 2027 | `daily_nhl_python.yml` disabled 2026-07-22<br>`nhl_model_pipeline.yml` failure 2026-11-12 |
| [fastRhockey-pwhl-data](https://github.com/sportsdataverse/fastRhockey-pwhl-data) | stale | yes | 2026-10-08 | 2026-12-02 | 2026 | `daily_pwhl_python.yml` success 2026-12-03<br>`pwhl_xg_cron.yml` success 2026-12-02 |
| [baseballr-data](https://github.com/sportsdataverse/baseballr-data) | idle | no | 2026-11-27 | 2026-11-27 | 2026 | `mlb_models_cron.yml` success 2026-10-31<br>`daily_ncaa_baseball.yml` failure 2026-08-01 |
| [sdv-reference-data](https://github.com/sportsdataverse/sdv-reference-data) | fresh | yes | 2026-11-30 | 2026-11-30 | 2027 | — |

## Red default-branch workflows

| repo | workflow | conclusion | last run | age (d) |
|---|---|---|---|---|
| sportsdataverse/baseballr-data | Update NCAA Baseball Data | failure | [run](https://github.com/sportsdataverse/baseballr-data/actions/runs/30698726326) | 124.0 |
| sportsdataverse/baseballr-data | tests | failure | [run](https://github.com/sportsdataverse/baseballr-data/actions/runs/46669157867) | 1.9 |
| sportsdataverse/cfbfastR | R-hub | failure | [run](https://github.com/sportsdataverse/cfbfastR/actions/runs/46355814912) | 3.3 |
| sportsdataverse/cfbfastR-cfb-data | CFB Ratings | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-data/actions/runs/46871313333) | 1.0 |
| sportsdataverse/cfbfastR-cfb-data | CFB Recruiting Projections | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-data/actions/runs/31015046584) | 119.9 |
| sportsdataverse/cfbfastR-cfb-raw | Scrape CFB Raw Data | cancelled | [run](https://github.com/sportsdataverse/cfbfastR-cfb-raw/actions/runs/33256748632) | 95.9 |
| sportsdataverse/cfbfastR-cfb-raw | orphan-scripts | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-raw/actions/runs/47014208412) | 0.4 |
| sportsdataverse/fastRhockey | R-hub | failure | [run](https://github.com/sportsdataverse/fastRhockey/actions/runs/46404238614) | 3.0 |
| sportsdataverse/fastRhockey | urlchecker | failure | [run](https://github.com/sportsdataverse/fastRhockey/actions/runs/46870955914) | 1.0 |
| sportsdataverse/fastRhockey-nhl-data | NHL xG Model Pipeline | failure | [run](https://github.com/sportsdataverse/fastRhockey-nhl-data/actions/runs/43147042866) | 21.4 |
| sportsdataverse/hoopR | R-hub | cancelled | [run](https://github.com/sportsdataverse/hoopR/actions/runs/46434183034) | 2.9 |
| sportsdataverse/hoopR-nba-raw | tests | failure | [run](https://github.com/sportsdataverse/hoopR-nba-raw/actions/runs/46879914930) | 1.0 |
| sportsdataverse/hoopR-nba-stats-data | NBA Model Datasets | failure | [run](https://github.com/sportsdataverse/hoopR-nba-stats-data/actions/runs/41791350576) | 29.2 |
| sportsdataverse/hoopR-nba-stats-data | orphan-scripts | failure | [run](https://github.com/sportsdataverse/hoopR-nba-stats-data/actions/runs/47015565745) | 0.4 |
| sportsdataverse/hoopR-nba-stats-raw | orphan-scripts | failure | [run](https://github.com/sportsdataverse/hoopR-nba-stats-raw/actions/runs/43557893472) | 19.3 |
| sportsdataverse/ncaa-mbb-hoops-raw | tests | failure | [run](https://github.com/sportsdataverse/ncaa-mbb-hoops-raw/actions/runs/43314603538) | 20.6 |
| sportsdataverse/ncaa-wbb-hoops-raw | orphan-scripts | failure | [run](https://github.com/sportsdataverse/ncaa-wbb-hoops-raw/actions/runs/42785104475) | 23.1 |
| sportsdataverse/ncaa-wbb-hoops-raw | tests | failure | [run](https://github.com/sportsdataverse/ncaa-wbb-hoops-raw/actions/runs/43314623437) | 20.6 |
| sportsdataverse/sdvmodels | pkgdown | cancelled | [run](https://github.com/sportsdataverse/sdvmodels/actions/runs/45522579185) | 8.5 |
| sportsdataverse/sdvmodels | test-coverage | cancelled | [run](https://github.com/sportsdataverse/sdvmodels/actions/runs/45522578899) | 8.5 |
| sportsdataverse/sdvplotR | pkgdown | failure | [run](https://github.com/sportsdataverse/sdvplotR/actions/runs/46529991171) | 2.5 |
| sportsdataverse/sportsdataverse-R | pkgdown | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-R/actions/runs/45522610199) | 8.5 |
| sportsdataverse/sportsdataverse-R | test-coverage | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-R/actions/runs/45522610121) | 8.5 |
| sportsdataverse/sportsdataverse-baseball-data | Update Statcast PBP | failure | [run](https://github.com/sportsdataverse/sportsdataverse-baseball-data/actions/runs/46500910884) | 2.7 |
| sportsdataverse/sportsdataverse-js | Live smoke | failure | [run](https://github.com/sportsdataverse/sportsdataverse-js/actions/runs/46529661141) | 2.6 |
| sportsdataverse/sportsdataverse-js | Vendor sync (sdv-py) | failure | [run](https://github.com/sportsdataverse/sportsdataverse-js/actions/runs/46575222271) | 2.3 |
| sportsdataverse/sportsdataverse-py | live tests | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/46370696734) | 3.2 |
| sportsdataverse/sportsdataverse-py | live-tests-cron | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/46824854550) | 1.2 |
| sportsdataverse/sportsdataverse-py | quality | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/47077447692) | 0.1 |
| sportsdataverse/sportsdataverse-web | Update data | failure | [run](https://github.com/sportsdataverse/sportsdataverse-web/actions/runs/33084519531) | 97.9 |
| sportsdataverse/sportypy | dimensions-drift | failure | [run](https://github.com/sportsdataverse/sportypy/actions/runs/46506687931) | 2.6 |
| sportsdataverse/wehoop | R-hub | failure | [run](https://github.com/sportsdataverse/wehoop/actions/runs/46436840617) | 2.9 |

## Open PRs (most idle first)

| repo | PR | author | age (d) | idle (d) | draft |
|---|---|---|---|---|---|
| sportsdataverse/sportypy | [#13](https://github.com/sportsdataverse/sportypy/pull/13) Fix boundary filtering for constrained statistical plots | bensynapse | 80.9 | 59.1 |  |
| sportsdataverse/sportyR | [#42](https://github.com/sportsdataverse/sportyR/pull/42) first push - bwf specification for badminton court | AimanFariz | 557.3 | 42.2 |  |
| sportsdataverse/sportsdataverse-js | [#136](https://github.com/sportsdataverse/sportsdataverse-js/pull/136) chore(vendor): sync sdv-py codegen YAML to 39e9f0e77c | github-actions[bot] | 16.5 | 16.5 |  |
| sportsdataverse/sdvplot-js | [#101](https://github.com/sportsdataverse/sdvplot-js/pull/101) chore(release): version packages | github-actions[bot] | 34.3 | 7.4 |  |
| sportsdataverse/hoopR-nba-stats-data | [#62](https://github.com/sportsdataverse/hoopR-nba-stats-data/pull/62) feat(possessions): BB-D44 2-for-1 columns on the possessions table | saiemgilani | 6.3 | 6.3 |  |
| sportsdataverse/wehoop-wnba-stats-data | [#37](https://github.com/sportsdataverse/wehoop-wnba-stats-data/pull/37) feat(possessions): BB-D44 2-for-1 columns on the possessions table | saiemgilani | 6.3 | 6.3 |  |
| sportsdataverse/sportypy | [#45](https://github.com/sportsdataverse/sportypy/pull/45) build(deps-dev): bump ruff from 0.17.4 to 0.17.6 in the python-deps gr | dependabot[bot] | 4.1 | 4.1 |  |
| sportsdataverse/sdvplot | [#187](https://github.com/sportsdataverse/sdvplot/pull/187) build(deps): bump the python-deps group across 1 directory with 9 upda | dependabot[bot] | 2.6 | 2.6 |  |
| sportsdataverse/sdvplot | [#174](https://github.com/sportsdataverse/sdvplot/pull/174) build(deps): bump astral-sh/setup-uv from 10.3.3 to 10.4.0 in the acti | dependabot[bot] | 9.7 | 2.6 |  |
| sportsdataverse/sdvplot | [#173](https://github.com/sportsdataverse/sdvplot/pull/173) docs(tutorials): weekly refresh of executed notebook pages and home fi | github-actions[bot] | 16.5 | 2.3 |  |
| sportsdataverse/sdv-assets | [#32](https://github.com/sportsdataverse/sdv-assets/pull/32) data: monthly capture 2026-12-01 | saiemgilani | 2.1 | 2.1 |  |
| sportsdataverse/wehoop | [#143](https://github.com/sportsdataverse/wehoop/pull/143) fix(wbb): build Division I team membership by season | Carsonbrodsky | 1.8 | 1.8 |  |
| sportsdataverse/sportypy | [#48](https://github.com/sportsdataverse/sportypy/pull/48) fix(surfaces): layer areas below heatmaps and markings below scatter p | rossdrucker | 1.2 | 1.2 |  |
| sportsdataverse/sportypy | [#49](https://github.com/sportsdataverse/sportypy/pull/49) docs(claude): add how to handle Sourcery reviews | rossdrucker | 1.2 | 1.1 |  |
| sportsdataverse/sportypy | [#47](https://github.com/sportsdataverse/sportypy/pull/47) feat(flag-football): add flag football fields ported from sportyR | rossdrucker | 1.2 | 1.1 |  |
| sportsdataverse/sportypy | [#50](https://github.com/sportsdataverse/sportypy/pull/50) fix(surfaces): keep added features and state intact across updates and | rossdrucker | 0.5 | 0.5 |  |
| saiemgilani/game-on-paper-app | [#599](https://github.com/saiemgilani/game-on-paper-app/pull/599) docs(changelog): football batch 3 and the basketball launch (DRAFT, me | saiemgilani | 0.5 | 0.5 | y |
| saiemgilani/game-on-paper-app | [#597](https://github.com/saiemgilani/game-on-paper-app/pull/597) feat(basketball): publish the NBA and the NBA Cup page (DRAFT, owner h | saiemgilani | 1.0 | 0.5 | y |
| saiemgilani/game-on-paper-app | [#596](https://github.com/saiemgilani/game-on-paper-app/pull/596) feat(basketball): promote the 31 batch 1 section flags (DRAFT, owner h | saiemgilani | 1.0 | 0.4 | y |
| sportsdataverse/sportsdataverse-py | [#1467](https://github.com/sportsdataverse/sportsdataverse-py/pull/1467) feat(nba): elevation for every NBA/WNBA game site | saiemgilani | 0.3 | 0.3 |  |
| sportsdataverse/sdv-reference-data | [#28](https://github.com/sportsdataverse/sdv-reference-data/pull/28) feat(venues): espn_venues, one row per ESPN venue with location, eleva | saiemgilani | 0.1 | 0.1 |  |
| saiemgilani/game-on-paper-app | [#595](https://github.com/saiemgilani/game-on-paper-app/pull/595) feat(basketball): make the four basketball leagues public (DRAFT, owne | saiemgilani | 1.0 | 0.1 | y |
| sportsdataverse/cfb4th | [#21](https://github.com/sportsdataverse/cfb4th/pull/21) fix: pass the second-half kickoff flag to cfbfastR's fourth-down surfa | saiemgilani | 0.0 | 0.0 |  |
| saiemgilani/game-on-paper-app | [#609](https://github.com/saiemgilani/game-on-paper-app/pull/609) feat(admin): changelog of merged PRs with their feedback, and an Admin | saiemgilani | 0.0 | 0.0 |  |
| saiemgilani/game-on-paper-app | [#607](https://github.com/saiemgilani/game-on-paper-app/pull/607) fix(leaderboards): size the player board's columns before its rows str | saiemgilani | 0.2 | 0.0 |  |

## Open issues

Stale = unassigned with no update for at least 7 days.

| repo | open issues | stale unassigned |
|---|---|---|
| sportsdataverse/sportsdataverse-py | 12 | 9 |
| BillPetti/baseballr | 9 | 7 |
| sportsdataverse/hoopR-nba-data | 6 | 6 |
| sportsdataverse/sportsdataverse-data | 6 | 5 |
| sportsdataverse/wehoop-wnba-data | 5 | 5 |
| saiemgilani/game-on-paper-app | 6 | 5 |
| sportsdataverse/sportyR | 5 | 4 |
| sportsdataverse/wehoop-wbb-data | 4 | 4 |
| sportsdataverse/fastRhockey-nhl-data | 4 | 4 |
| sportsdataverse/.github | 4 | 3 |
| sportsdataverse/hoopR-mbb-data | 3 | 3 |
| sportsdataverse/hoopR-nba-stats-data | 4 | 3 |
| sportsdataverse/cfbfastR-cfb-data | 5 | 3 |
| sportsdataverse/softballR | 2 | 2 |
| sportsdataverse/wehoop-wnba-stats-data | 2 | 2 |
| sportsdataverse/nfl-data | 2 | 2 |
| sportsdataverse/hoopR | 2 | 1 |
| sportsdataverse/sportsdataverse-js | 3 | 1 |
| sportsdataverse/cfbfastR | 2 | 1 |
| sportsdataverse/cfbfastR-data | 1 | 1 |
| sportsdataverse/cfb4th | 1 | 1 |
| sportsdataverse/sportypy | 2 | 1 |
| sportsdataverse/baseballr-data | 1 | 1 |
| sportsdataverse/softballR-data | 1 | 1 |
| sportsdataverse/sdvmodels | 1 | 1 |
| sportsdataverse/hoopR-nba-stats-raw | 2 | 1 |
| sportsdataverse/ncaa-wbb-hoops-data | 1 | 1 |
| sportsdataverse/ncaa-mbb-hoops-data | 2 | 1 |
| sportsdataverse/ncaa-mfb-football-data | 1 | 1 |
| sportsdataverse/wehoop | 1 | 0 |
| sportsdataverse/sportsdataverse-R | 1 | 0 |
| sportsdataverse/fastRhockey | 1 | 0 |
| sportsdataverse/sdvplot | 1 | 0 |

## Release-asset freshness (data producers)

| repo | latest tag | releases | newest asset | age (d) | last push (d) |
|---|---|---|---|---|---|
| sportsdataverse/hoopR-nba-stats-raw | nba-stats-raw-json | 1 | 2026-10-11T15:55 | 52.8 | 0.9 |
| sportsdataverse/wehoop-wnba-stats-raw | wnba-stats-raw-json | 1 | 2026-07-29T21:35 | 126.6 | 3.0 |
| sportsdataverse/amf-location-data | amf_tracking_parquet | 2 | 2024-11-18T08:20 | 745.1 | 52.1 |
| sportsdataverse/sportsdataverse-data | soccer_transfermarkt | 393 | 2026-12-03T11:11 | 0.0 | 3.5 |
| sportsdataverse/cfbfastR-cfb-data | espn_cfb_team_box | 19 |  | None | 0.0 |

## Package repos — latest release

| repo | latest tag | published | last push (d) |
|---|---|---|---|
| BillPetti/baseballr | v2.0.0 | 2026-08-27 | 2.5 |
| sportsdataverse/cfb4th | model_archive | 2026-10-09 | 0.0 |
| sportsdataverse/cfbfastR | v3.0.0 | 2026-08-27 | 0.0 |
| sportsdataverse/cfbseedR | v0.3.0 | 2026-11-30 | 0.2 |
| sportsdataverse/fastRhockey | v1.0.0 | 2026-08-27 | 0.2 |
| sportsdataverse/hoopR | v3.1.0 | 2026-08-27 | 0.2 |
| sportsdataverse/oddsapiR | v1.0.1 | 2026-08-28 | 0.2 |
| sportsdataverse/sdvplot | v0.1.1 | 2026-10-26 | 0.2 |
| sportsdataverse/sdvplot-js | @sportsdataverse/sporty@0.2.0 | 2026-10-30 | 0.2 |
| sportsdataverse/sdvplotR | sdvplotr_infrastructure | 2026-09-26 | 0.2 |
| sportsdataverse/sportsdataverse-js | v4.0.0 | 2026-10-09 | 0.2 |
| sportsdataverse/sportsdataverse-py | v0.2.0b1 | 2026-10-26 | 0.1 |
| sportsdataverse/sportyR | v2.4.6 | 2026-11-30 | 0.2 |
| sportsdataverse/sportypy | v1.2.6 | 2026-11-14 | 0.2 |
| sportsdataverse/wehoop | v3.0.0 | 2026-08-27 | 0.2 |

## Unmapped release tags

9 `sportsdataverse/sportsdataverse-data` tags have no producer in `producers.json` (unattributed on purpose until the publishing code is found; never guessed).

- `phf_pbp`
- `phf_player_boxscores`
- `phf_schedules`
- `phf_team_boxscores`
- `ncaa_mhockey_groups`
- `ncaa_whockey_groups`
- `ncaa_softball_crosswalk`
- `soccer_transfermarkt`
- `nhl_xg_models`

## Warnings

Config and collection problems found by this run.

- none

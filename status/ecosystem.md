# SportsDataverse ecosystem status

_80 public repos · generated 2026-12-15T06:54Z by `.github/workflows/ecosystem-status.yml` · machine-readable twins: `ecosystem.json`, `summary.json` · badges: `badges/`._

**Coverage:** 14/17 producers in season · 8 stale tags · 0 empty tags · 5 behind the season · 0 cron gaps · 0 with no public cron · 10 publishing partly or fully off GitHub (not checked) · 0 cron windows unknown · 17 harness ERRORs · first run, no diff yet · not checked: droplet crons, season rollover, schedule_active

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

- [sportsdataverse-data release tags — freshness](#sportsdataverse-data-release-tags--freshness)
- [Producers](#producers)
- [Tag problems](#tag-problems)
- [Coverage: cron windows vs season](#coverage-cron-windows-vs-season)
- [Red default-branch workflows](#red-default-branch-workflows)
- [Open PRs (most idle first)](#open-prs-most-idle-first)
- [Open issues](#open-issues)
- [Release-asset freshness (data producers)](#release-asset-freshness-data-producers)
- [Package repos — latest release](#package-repos--latest-release)
- [Unmapped release tags](#unmapped-release-tags)
- [Warnings](#warnings)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## sportsdataverse-data release tags — freshness

427 tags on `sportsdataverse/sportsdataverse-data`, stalest first (tags with no assets last). `producer` comes from `producers.json`; `first season` / `through season` are the oldest / newest season year in the tag's asset names (SDV end-year convention). `state` is per tag, on the producer's season window and the tag's `window (d)`: stale (including a tag with nothing since the season opened, once its window has passed), empty, idle (off-season), snapshot (a one-off pre-rebuild copy) or unwatched (no producer, a window of null for annual and on-retrain outputs, or another league's snapshot). `current season` is no when the tag lacks the season its producer's play-by-play has reached.

| tag | producer | state | assets | newest asset | age (d) | window (d) | first season | through season | current season |
|---|---|---|---|---|---|---|---|---|---|
| cfb_recruiting_proj | cfbfastR-cfb-data | stale | 11 | 2026-08-06T08:07 | 130.9 | 12 | 2016 | 2025 | **no** |
| ncaa_mbb_rapm_within_team | ncaa-mbb-hoops-data | stale | 55 | 2026-08-24T02:01 | 113.2 | 14 | 2010 | 2026 | **no** |
| ncaa_wbb_rapm_within_team | ncaa-wbb-hoops-data | stale | 55 | 2026-08-24T02:04 | 113.2 | 14 | 2010 | 2026 | **no** |
| ncaa_wbb_rapm | ncaa-wbb-hoops-data | stale | 52 | 2026-08-24T08:32 | 112.9 | 14 | 2011 | 2026 | **no** |
| cfb_team_info | cfbfastR-cfb-data | unwatched | 52 | 2026-08-27T11:01 | 109.8 |  | 2001 | 2026 |  |
| espn_cfb_teams | cfbfastR-cfb-data | unwatched | 78 | 2026-08-27T11:09 | 109.8 |  | 2001 | 2026 |  |
| nfl_4th_down_models | nfl-data | unwatched | 6 | 2026-09-02T18:28 | 103.5 |  |  |  |  |
| phf_pbp |  | unwatched | 7 | 2026-09-02T18:29 | 103.5 |  | 2016 | 2023 |  |
| phf_player_boxscores |  | unwatched | 10 | 2026-09-02T18:29 | 103.5 |  | 2016 | 2023 |  |
| phf_schedules |  | unwatched | 10 | 2026-09-02T18:29 | 103.5 |  | 2016 | 2023 |  |
| phf_team_boxscores |  | unwatched | 10 | 2026-09-02T18:29 | 103.5 |  | 2016 | 2023 |  |
| pwhl_shootout | fastRhockey-pwhl-data | stale | 7 | 2026-10-08T13:30 | 67.7 | 10 | 2026 | 2026 | **no** |
| espn_nba_draft | hoopR-nba-data | unwatched | 80 | 2026-10-11T11:57 | 64.8 |  | 2003 | 2027 |  |
| wnba_stats_coaches | wehoop-wnba-stats-data | idle | 92 | 2026-10-11T13:12 | 64.7 | 7 | 1997 | 2026 | yes |
| wnba_stats_draft | wehoop-wnba-stats-data | idle | 95 | 2026-10-11T13:12 | 64.7 | 7 | 1997 | 2026 | yes |
| wnba_stats_standings | wehoop-wnba-stats-data | idle | 8 | 2026-10-11T13:14 | 64.7 | 7 | 2026 | 2026 | yes |
| mlb_parks | sdv-reference-data | unwatched | 2 | 2026-10-11T15:00 | 64.7 |  |  |  |  |
| nfl_ngs_teams | nfl-ngs-data | unwatched | 33 | 2026-10-12T06:52 | 64.0 |  | 2013 | 2026 |  |
| nba_stats_draft_combine | hoopR-nba-stats-data | unwatched | 137 | 2026-10-18T14:16 | 57.7 |  | 2001 | 2027 |  |
| wnba_stats_game_rosters | wehoop-wnba-stats-data | idle | 95 | 2026-10-27T13:13 | 48.7 | 7 | 1997 | 2026 | yes |
| ncaa_mfb_teams | ncaa-mfb-football-data | unwatched | 46 | 2026-10-27T17:13 | 48.6 |  | 2013 | 2026 |  |
| ncaa_mfb_rosters | ncaa-mfb-football-data | stale | 46 | 2026-10-27T17:13 | 48.6 | 12 | 2013 | 2026 | yes |
| nfl_model_pbp_backup_rev7_20261027 | nfl-data | snapshot | 14 | 2026-10-27T18:09 | 48.5 |  |  |  |  |
| mlb_pbp | baseballr-data | idle | 121 | 2026-10-29T12:33 | 46.8 | 7 | 1988 | 2026 | yes |
| mlb_pitches | baseballr-data | idle | 121 | 2026-10-29T12:34 | 46.8 | 7 | 1988 | 2026 | yes |
| mlb_runners | baseballr-data | idle | 121 | 2026-10-29T12:35 | 46.8 | 7 | 1988 | 2026 | yes |
| mlb_schedules | baseballr-data | idle | 121 | 2026-10-29T12:35 | 46.8 | 7 | 1988 | 2026 | yes |
| wnba_stats_lineups | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:13 | 44.7 | 7 | 2026 | 2026 | yes |
| wnba_stats_metric_curves | wehoop-wnba-stats-data | idle | 93 | 2026-10-31T13:13 | 44.7 | 7 | 1997 | 2026 | yes |
| wnba_stats_officials | wehoop-wnba-stats-data | idle | 74 | 2026-10-31T13:13 | 44.7 | 7 | 2004 | 2026 | yes |
| wnba_stats_player_boxscores | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:14 | 44.7 | 7 | 2026 | 2026 | yes |
| wnba_stats_player_season_stats | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:14 | 44.7 | 7 | 2026 | 2026 | yes |
| wnba_stats_rolling_windows | wehoop-wnba-stats-data | idle | 93 | 2026-10-31T13:14 | 44.7 | 7 | 1997 | 2026 | yes |
| wnba_stats_rosters | wehoop-wnba-stats-data | idle | 95 | 2026-10-31T13:15 | 44.7 | 7 | 1997 | 2026 | yes |
| wnba_stats_shots | wehoop-wnba-stats-data | idle | 95 | 2026-10-31T13:15 | 44.7 | 7 | 1997 | 2026 | yes |
| wnba_stats_team_boxscores | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:15 | 44.7 | 7 | 2026 | 2026 | yes |
| wnba_stats_team_season_stats | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:16 | 44.7 | 7 | 2026 | 2026 | yes |
| wnba_stats_leaguedash | wehoop-wnba-stats-data | idle | 771 | 2026-10-31T14:06 | 44.7 | 7 | 1997 | 2026 | yes |
| ncaa_mhockey_groups |  | unwatched | 66 | 2026-11-03T00:16 | 42.3 |  | 1999 | 2027 |  |
| ncaa_whockey_groups |  | unwatched | 66 | 2026-11-03T00:16 | 42.3 |  | 1999 | 2027 |  |
| mlb_groups | sdv-reference-data | unwatched | 263 | 2026-11-03T11:20 | 41.8 |  | 1950 | 2026 |  |
| wnba_groups | sdv-reference-data | unwatched | 75 | 2026-11-03T11:38 | 41.8 |  | 1997 | 2026 |  |
| nba_stats_draft | hoopR-nba-stats-data | unwatched | 95 | 2026-11-08T14:06 | 36.7 |  | 1997 | 2027 |  |
| mlb_statcast | baseballr-data | idle | 40 | 2026-11-09T13:37 | 35.7 | 7 | 2015 | 2026 | yes |
| espn_wnba_schedules | wehoop-wnba-data | idle | 100 | 2026-11-13T10:18 | 31.9 | 7 | 1997 | 2026 | yes |
| espn_wnba_standings | wehoop-wnba-data | idle | 80 | 2026-11-13T10:19 | 31.9 | 7 | 2002 | 2026 | yes |
| espn_wnba_game_rosters | wehoop-wnba-data | idle | 80 | 2026-11-13T10:19 | 31.9 | 7 | 2002 | 2026 | yes |
| espn_wnba_draft | wehoop-wnba-data | idle | 32 | 2026-11-13T11:16 | 31.8 | 7 | 2018 | 2026 | yes |
| espn_wnba_team_season_stats | wehoop-wnba-data | idle | 95 | 2026-11-13T12:56 | 31.7 | 7 | 1997 | 2026 | yes |
| espn_wnba_player_core | wehoop-wnba-data | idle | 79 | 2026-11-13T13:16 | 31.7 | 7 | 2002 | 2026 | yes |
| wnba_stats_matchups | wehoop-wnba-stats-data | idle | 45 | 2026-11-21T06:29 | 24.0 | 7 | 2023 | 2026 | yes |
| espn_wnba_officials | wehoop-wnba-data | idle | 77 | 2026-11-22T15:03 | 22.7 | 7 | 2003 | 2026 | yes |
| ncaa_baseball_crosswalk | baseballr-data | idle | 5 | 2026-11-25T19:57 | 19.5 | 7 |  |  |  |
| ncaa_softball_crosswalk |  | unwatched | 5 | 2026-11-25T19:57 | 19.5 |  |  |  |  |
| ncaa_baseball_groups | sdv-reference-data | unwatched | 42 | 2026-11-25T19:57 | 19.5 |  | 2010 | 2026 |  |
| ncaa_softball_groups | sdv-reference-data | unwatched | 98 | 2026-11-25T19:57 | 19.5 |  | 1982 | 2026 |  |
| soccer_transfermarkt |  | unwatched | 11 | 2026-11-27T05:07 | 18.1 |  |  |  |  |
| cfb_groups | sdv-reference-data | unwatched | 329 | 2026-11-30T14:37 | 14.7 |  | 1950 | 2026 |  |
| mbb_groups | sdv-reference-data | unwatched | 67 | 2026-11-30T14:37 | 14.7 |  | 2002 | 2027 |  |
| nba_groups | sdv-reference-data | unwatched | 129 | 2026-11-30T14:37 | 14.7 |  | 1971 | 2027 |  |
| nfl_groups | sdv-reference-data | unwatched | 129 | 2026-11-30T14:37 | 14.7 |  | 1970 | 2026 |  |
| nhl_groups | sdv-reference-data | unwatched | 229 | 2026-11-30T14:37 | 14.7 |  | 1950 | 2027 |  |
| wbb_groups | sdv-reference-data | unwatched | 67 | 2026-11-30T14:37 | 14.7 |  | 2002 | 2027 |  |
| espn_wnba_player_season_stats | wehoop-wnba-data | idle | 95 | 2026-11-30T19:55 | 14.5 | 7 | 1997 | 2026 | yes |
| cfb_recruits | cfbfastR-cfb-data | stale | 27 | 2026-12-02T16:41 | 12.6 | 12 | 2002 | 2026 | yes |
| nfl_model_artifacts | nfl-data | unwatched | 31 | 2026-12-03T07:36 | 12.0 |  |  |  |  |
| nhl_pregame_snapshots | fastRhockey-nhl-data | stale | 5 | 2026-12-03T08:07 | 11.9 | 8 | 2027 | 2027 | yes |
| ncaa_baseball_rosters | baseballr-data | idle | 52 | 2026-12-05T02:12 | 10.2 | 7 | 2011 | 2026 | yes |
| ncaa_baseball_teams | baseballr-data | idle | 52 | 2026-12-05T02:14 | 10.2 | 7 | 2011 | 2026 | yes |
| ncaa_baseball_games | baseballr-data | idle | 49 | 2026-12-05T02:19 | 10.2 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_situational_stats | baseballr-data | idle | 49 | 2026-12-05T02:30 | 10.2 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_player_stats | baseballr-data | idle | 49 | 2026-12-05T02:38 | 10.2 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_team_stats | baseballr-data | idle | 49 | 2026-12-05T02:52 | 10.2 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_linescore | baseballr-data | idle | 49 | 2026-12-05T02:57 | 10.2 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_schedules | baseballr-data | idle | 64 | 2026-12-05T03:00 | 10.2 | 7 | 2011 | 2026 | yes |
| ncaa_baseball_pbp | baseballr-data | idle | 56 | 2026-12-05T03:52 | 10.1 | 7 | 2012 | 2026 | yes |
| espn_cfb_model_artifacts | cfbfastR-cfb-data | unwatched | 1 | 2026-12-05T13:54 | 9.7 |  |  |  |  |
| espn_nba_pbp_pre_order_2026-12 | hoopR-nba-data | snapshot | 82 | 2026-12-05T15:29 | 9.6 |  | 2002 | 2027 |  |
| espn_wnba_pbp_pre_order_2026-12 | wehoop-wnba-data | snapshot | 79 | 2026-12-05T15:45 | 9.6 |  | 2002 | 2026 |  |
| espn_mens_college_basketball_pbp_pre_order_2026-12 | hoopR-mbb-data | snapshot | 73 | 2026-12-05T18:44 | 9.5 |  | 2003 | 2027 |  |
| espn_womens_college_basketball_pbp_pre_order_2026-12 | wehoop-wbb-data | snapshot | 76 | 2026-12-05T20:46 | 9.4 |  | 2004 | 2027 |  |
| nba_stats_pbp_pre_order_2026-12 | hoopR-nba-stats-data | snapshot | 94 | 2026-12-05T21:11 | 9.4 |  | 1997 | 2027 |  |
| wnba_stats_pbp_pre_order_2026-12 | wehoop-wnba-stats-data | snapshot | 99 | 2026-12-05T21:21 | 9.4 |  | 1997 | 2026 |  |
| nba_stats_possessions_pre_order_2026-12 | hoopR-nba-stats-data | snapshot | 94 | 2026-12-05T21:34 | 9.4 |  | 1997 | 2027 |  |
| wnba_stats_possessions_pre_order_2026-12 | wehoop-wnba-stats-data | snapshot | 91 | 2026-12-05T21:38 | 9.4 |  | 1997 | 2026 |  |
| nba_stats_lineups_pre_order_2026-12 | hoopR-nba-stats-data | snapshot | 64 | 2026-12-05T21:47 | 9.4 |  | 2008 | 2027 |  |
| wnba_stats_lineups_pre_order_2026-12 | wehoop-wnba-stats-data | snapshot | 8 | 2026-12-05T21:47 | 9.4 |  | 2026 | 2026 |  |
| nba_stats_game_lineups_pre_order_2026-12 | hoopR-nba-stats-data | snapshot | 94 | 2026-12-05T21:53 | 9.4 |  | 1997 | 2027 |  |
| wnba_stats_game_lineups_pre_order_2026-12 | wehoop-wnba-stats-data | snapshot | 91 | 2026-12-05T21:56 | 9.4 |  | 1997 | 2026 |  |
| wnba_crosswalk | wehoop-wnba-data | idle | 232 | 2026-12-06T17:23 | 8.6 | 7 | 2002 | 2026 | yes |
| cfb_poll_analytics | cfbfastR-cfb-data | fresh | 73 | 2026-12-06T21:35 | 8.4 | 12 | 2004 | 2026 | yes |
| cfb_poll_week_summary | cfbfastR-cfb-data | fresh | 73 | 2026-12-06T21:36 | 8.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_power_index | cfbfastR-cfb-data | fresh | 81 | 2026-12-07T09:33 | 7.9 | 12 | 2005 | 2026 | yes |
| wnba_stats_gravity | wehoop-wnba-stats-data | idle | 9 | 2026-12-07T18:49 | 7.5 | 7 | 2025 | 2026 | yes |
| wnba_stats_shot_quality | wehoop-wnba-stats-data | idle | 9 | 2026-12-07T18:49 | 7.5 | 7 | 2025 | 2026 | yes |
| cfb_fpi_weekly | cfbfastR-cfb-data | fresh | 70 | 2026-12-08T03:16 | 7.2 | 12 | 2005 | 2026 | yes |
| nba_stats_coaches | hoopR-nba-stats-data | fresh | 97 | 2026-12-08T19:20 | 6.5 | 8 | 1997 | 2027 | yes |
| venues |  | unwatched | 2 | 2026-12-11T06:21 | 4.0 |  |  |  |  |
| ncaa_mbb_team_ids | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-11T12:30 | 3.8 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_team_rosters | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-11T12:32 | 3.8 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_team_ids | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-11T12:50 | 3.8 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_team_rosters | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-11T12:51 | 3.8 | 14 | 2010 | 2027 | yes |
| nhl_xg_models |  | unwatched | 12 | 2026-12-11T15:12 | 3.7 |  |  |  |  |
| wnba_stats_game_lineups | wehoop-wnba-stats-data | idle | 91 | 2026-12-11T16:13 | 3.6 | 7 | 1997 | 2026 | yes |
| wnba_stats_pbp | wehoop-wnba-stats-data | idle | 99 | 2026-12-11T16:13 | 3.6 | 7 | 1997 | 2026 | yes |
| wnba_stats_possessions | wehoop-wnba-stats-data | idle | 91 | 2026-12-11T16:13 | 3.6 | 7 | 1997 | 2026 | yes |
| espn_wnba_team_boxscores | wehoop-wnba-data | idle | 76 | 2026-12-11T17:47 | 3.5 | 7 | 2003 | 2026 | yes |
| espn_wnba_player_boxscores | wehoop-wnba-data | idle | 79 | 2026-12-11T17:48 | 3.5 | 7 | 2002 | 2026 | yes |
| nfl_ratings_weekly | nfl-data | fresh | 32 | 2026-12-11T19:23 | 3.5 | 10 | 1999 | 2026 | yes |
| espn_wnba_pbp | wehoop-wnba-data | idle | 79 | 2026-12-12T00:04 | 3.3 | 7 | 2002 | 2026 | yes |
| espn_wnba_shots | wehoop-wnba-data | idle | 80 | 2026-12-12T00:04 | 3.3 | 7 | 2002 | 2026 | yes |
| mlb_hitting_models | baseballr-data | idle | 182 | 2026-12-12T02:46 | 3.2 | 7 | 2015 | 2026 | yes |
| mlb_fielding_models | baseballr-data | idle | 221 | 2026-12-12T02:49 | 3.2 | 7 | 2015 | 2026 | yes |
| mlb_pitching_models | baseballr-data | idle | 221 | 2026-12-12T02:51 | 3.2 | 7 | 2015 | 2026 | yes |
| mlb_game_state | baseballr-data | idle | 149 | 2026-12-12T05:39 | 3.1 | 7 | 2015 | 2026 | yes |
| wnba_stats_player_game_logs | wehoop-wnba-stats-data | idle | 95 | 2026-12-13T03:25 | 2.1 | 7 | 1997 | 2026 | yes |
| wnba_stats_schedules | wehoop-wnba-stats-data | idle | 105 | 2026-12-13T03:25 | 2.1 | 7 | 1997 | 2026 | yes |
| nhl_shootout | fastRhockey-nhl-data | fresh | 58 | 2026-12-13T08:08 | 1.9 | 8 | 2010 | 2027 | yes |
| espn_cfb_rosters | cfbfastR-cfb-data | fresh | 76 | 2026-12-13T09:39 | 1.9 | 12 | 2004 | 2026 | yes |
| espn_cfb_team_box | cfbfastR-cfb-data | fresh | 95 | 2026-12-13T09:48 | 1.9 | 12 | 2004 | 2026 | yes |
| espn_cfb_drives | cfbfastR-cfb-data | fresh | 95 | 2026-12-13T09:48 | 1.9 | 12 | 2004 | 2026 | yes |
| espn_cfb_player_box | cfbfastR-cfb-data | fresh | 95 | 2026-12-13T09:48 | 1.9 | 12 | 2004 | 2026 | yes |
| espn_cfb_play_participants | cfbfastR-cfb-data | fresh | 55 | 2026-12-13T09:48 | 1.9 | 12 | 2014 | 2026 | yes |
| espn_cfb_betting | cfbfastR-cfb-data | fresh | 95 | 2026-12-13T09:49 | 1.9 | 12 | 2004 | 2026 | yes |
| espn_cfb_schedules | cfbfastR-cfb-data | fresh | 95 | 2026-12-13T09:49 | 1.9 | 12 | 2004 | 2026 | yes |
| espn_cfb_linescores | cfbfastR-cfb-data | fresh | 95 | 2026-12-13T09:49 | 1.9 | 12 | 2004 | 2026 | yes |
| espn_cfb_game_rosters | cfbfastR-cfb-data | fresh | 95 | 2026-12-13T09:50 | 1.9 | 12 | 2004 | 2026 | yes |
| cfb_model_artifacts | cfbfastR-cfb-data | unwatched | 38 | 2026-12-13T09:54 | 1.9 |  |  |  |  |
| cfb_team_portal | cfbfastR-cfb-data | fresh | 14 | 2026-12-13T10:05 | 1.9 | 12 | 2015 | 2026 | yes |
| wnba_current_impact | wehoop-wnba-stats-data | idle | 62 | 2026-12-13T10:06 | 1.9 | 7 | 2007 | 2026 | yes |
| espn_cfb_adv_st_blocks | cfbfastR-cfb-data | fresh | 61 | 2026-12-13T10:17 | 1.9 | 12 | 2008 | 2026 | yes |
| espn_cfb_usage_st_blocks | cfbfastR-cfb-data | fresh | 61 | 2026-12-13T10:21 | 1.9 | 12 | 2008 | 2026 | yes |
| wnba_player_impact | wehoop-wnba-stats-data | idle | 186 | 2026-12-13T10:29 | 1.9 | 7 | 1997 | 2026 | yes |
| espn_cfb_adv_tackles | cfbfastR-cfb-data | fresh | 43 | 2026-12-13T11:15 | 1.8 | 12 | 2014 | 2026 | yes |
| espn_cfb_adv_position_group_tackles | cfbfastR-cfb-data | fresh | 43 | 2026-12-13T11:16 | 1.8 | 12 | 2014 | 2026 | yes |
| espn_cfb_usage_tackles | cfbfastR-cfb-data | fresh | 43 | 2026-12-13T11:20 | 1.8 | 12 | 2014 | 2026 | yes |
| espn_cfb_usage_position_group_tackles | cfbfastR-cfb-data | fresh | 43 | 2026-12-13T11:21 | 1.8 | 12 | 2014 | 2026 | yes |
| nfl_player_war | nfl-data | fresh | 68 | 2026-12-13T16:22 | 1.6 | 10 | 2006 | 2026 | yes |
| wnba_shot_value | wehoop-wnba-stats-data | idle | 183 | 2026-12-13T22:11 | 1.4 | 7 | 1997 | 2026 | yes |
| wnba_playtype_impact | wehoop-wnba-stats-data | idle | 15 | 2026-12-13T22:11 | 1.4 | 7 | 2023 | 2026 | yes |
| espn_wnba_rosters | wehoop-wnba-data | idle | 14 | 2026-12-13T22:29 | 1.4 | 7 | 2024 | 2026 | yes |
| espn_cfb_adv_turnover | cfbfastR-cfb-data | fresh | 73 | 2026-12-13T22:42 | 1.3 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_defensive | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T00:33 | 1.3 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_drives | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T00:34 | 1.3 | 12 | 2004 | 2026 | yes |
| nba_current_impact | hoopR-nba-stats-data | fresh | 65 | 2026-12-14T02:07 | 1.2 | 8 | 2007 | 2027 | yes |
| mbb_ratings | hoopR-mbb-data | fresh | 27 | 2026-12-14T04:02 | 1.1 | 7 | 2006 | 2027 | yes |
| mbb_player_value | hoopR-mbb-data | fresh | 28 | 2026-12-14T04:02 | 1.1 | 7 | 2006 | 2027 | yes |
| wbb_ratings | wehoop-wbb-data | fresh | 24 | 2026-12-14T04:03 | 1.1 | 7 | 2009 | 2027 | yes |
| wbb_player_value | wehoop-wbb-data | fresh | 20 | 2026-12-14T04:03 | 1.1 | 7 | 2014 | 2027 | yes |
| espn_cfb_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-14T04:11 | 1.1 |  | 2026 | 2026 |  |
| espn_mlb_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-14T04:11 | 1.1 |  | 2026 | 2026 |  |
| espn_nba_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-14T04:11 | 1.1 |  | 2027 | 2027 |  |
| espn_nfl_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-14T04:11 | 1.1 |  | 2026 | 2026 |  |
| espn_nhl_injuries | cfbfastR-cfb-data | unwatched | 4 | 2026-12-14T04:11 | 1.1 |  | 2026 | 2027 |  |
| espn_wnba_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-14T04:11 | 1.1 |  | 2026 | 2026 |  |
| espn_mlb_depthcharts | cfbfastR-cfb-data | unwatched | 3 | 2026-12-14T04:14 | 1.1 |  | 2026 | 2026 |  |
| espn_nba_depthcharts | cfbfastR-cfb-data | unwatched | 3 | 2026-12-14T04:14 | 1.1 |  | 2027 | 2027 |  |
| espn_nfl_depthcharts | cfbfastR-cfb-data | unwatched | 3 | 2026-12-14T04:14 | 1.1 |  | 2026 | 2026 |  |
| pwhl_xg_pbp | fastRhockey-pwhl-data | fresh | 17 | 2026-12-14T04:43 | 1.1 | 10 | 2024 | 2027 | yes |
| cfb_crosswalk | cfbfastR-cfb-data | fresh | 59 | 2026-12-14T07:19 | 1.0 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_defensive_players | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T07:35 | 1.0 | 12 | 2004 | 2026 | yes |
| cfb_matchup_line | cfbfastR-cfb-data | fresh | 40 | 2026-12-14T07:59 | 1.0 | 12 | 2015 | 2026 | yes |
| espn_cfb_adv_st_returners | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T08:00 | 1.0 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_st_returners | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T08:04 | 1.0 | 12 | 2004 | 2026 | yes |
| nhl_pbp_full | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:04 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_skater_boxscores | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:04 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_goalie_boxscores | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:04 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_team_boxscores | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:04 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_game_info | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:04 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_game_rosters | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:05 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_shifts | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:05 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_scoring | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:05 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_penalties | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:05 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_scratches | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:05 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_linescore | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:06 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_three_stars | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:06 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_officials | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:06 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_shots_by_period | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:06 | 1.0 | 8 | 2010 | 2027 | yes |
| nhl_pbp_lite | fastRhockey-nhl-data | fresh | 109 | 2026-12-14T08:06 | 0.9 | 8 | 2010 | 2027 | yes |
| nhl_player_boxscores | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:07 | 0.9 | 8 | 2010 | 2027 | yes |
| nhl_rosters | fastRhockey-nhl-data | fresh | 58 | 2026-12-14T08:07 | 0.9 | 8 | 2010 | 2027 | yes |
| nfl_team_summaries | nfl-data | fresh | 30 | 2026-12-14T08:55 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_passing | nfl-data | fresh | 30 | 2026-12-14T08:55 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_rushing | nfl-data | fresh | 30 | 2026-12-14T08:55 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_receiving | nfl-data | fresh | 30 | 2026-12-14T08:55 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_percentiles | nfl-data | fresh | 30 | 2026-12-14T08:55 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_player_percentiles | nfl-data | fresh | 30 | 2026-12-14T08:55 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_league_averages | nfl-data | fresh | 30 | 2026-12-14T08:56 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_team_opponent_splits | nfl-data | fresh | 30 | 2026-12-14T08:56 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_team_adjustment_ledger | nfl-data | fresh | 89 | 2026-12-14T08:56 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_metric_curves | nfl-data | fresh | 32 | 2026-12-14T08:56 | 0.9 | 10 | 1999 | 2026 | yes |
| nfl_defense_vs_position | nfl-data | fresh | 32 | 2026-12-14T08:56 | 0.9 | 10 | 1999 | 2026 | yes |
| espn_nfl_pbp | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_qa | nfl-data | fresh | 51 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_team_box | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_player_box | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_team | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_passing | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_rushing | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| nfl_model_pbp | nfl-data | fresh | 173 | 2026-12-14T08:57 | 0.9 | 10 | 1999 | 2026 | yes |
| espn_nfl_adv_receiving | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_defensive | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_turnover | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_drives | nfl-data | fresh | 26 | 2026-12-14T08:57 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_situational | nfl-data | fresh | 26 | 2026-12-14T08:58 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_defensive_players | nfl-data | fresh | 26 | 2026-12-14T08:58 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_specialists | nfl-data | fresh | 26 | 2026-12-14T08:58 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_play_participants | nfl-data | fresh | 14 | 2026-12-14T08:58 | 0.9 | 10 | 2014 | 2026 | yes |
| espn_nfl_drives | nfl-data | fresh | 26 | 2026-12-14T08:58 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_player_usage | nfl-data | fresh | 26 | 2026-12-14T08:58 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_position_group_usage | nfl-data | fresh | 14 | 2026-12-14T08:58 | 0.9 | 10 | 2014 | 2026 | yes |
| espn_nfl_adv_tackles | nfl-data | fresh | 14 | 2026-12-14T08:58 | 0.9 | 10 | 2014 | 2026 | yes |
| espn_nfl_adv_position_group_tackles | nfl-data | fresh | 14 | 2026-12-14T08:58 | 0.9 | 10 | 2014 | 2026 | yes |
| espn_nfl_adv_team_usage | nfl-data | fresh | 26 | 2026-12-14T08:58 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_drive_scripting | nfl-data | fresh | 26 | 2026-12-14T08:58 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_st_kickers | nfl-data | fresh | 26 | 2026-12-14T08:59 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_st_punters | nfl-data | fresh | 26 | 2026-12-14T08:59 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_st_returners | nfl-data | fresh | 26 | 2026-12-14T08:59 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_st_blocks | nfl-data | fresh | 23 | 2026-12-14T08:59 | 0.9 | 10 | 2005 | 2026 | yes |
| espn_nfl_adv_st_team | nfl-data | fresh | 26 | 2026-12-14T08:59 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_players | nfl-data | fresh | 26 | 2026-12-14T08:59 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_position_groups | nfl-data | fresh | 14 | 2026-12-14T08:59 | 0.9 | 10 | 2014 | 2026 | yes |
| espn_nfl_usage_tackles | nfl-data | fresh | 14 | 2026-12-14T08:59 | 0.9 | 10 | 2014 | 2026 | yes |
| espn_nfl_usage_position_group_tackles | nfl-data | fresh | 14 | 2026-12-14T08:59 | 0.9 | 10 | 2014 | 2026 | yes |
| espn_nfl_usage_teams | nfl-data | fresh | 26 | 2026-12-14T08:59 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_drive_scripting | nfl-data | fresh | 26 | 2026-12-14T08:59 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_st_kickers | nfl-data | fresh | 26 | 2026-12-14T08:59 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_st_punters | nfl-data | fresh | 26 | 2026-12-14T09:00 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_st_returners | nfl-data | fresh | 26 | 2026-12-14T09:00 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_st_blocks | nfl-data | fresh | 23 | 2026-12-14T09:00 | 0.9 | 10 | 2005 | 2026 | yes |
| espn_nfl_usage_st_team | nfl-data | fresh | 26 | 2026-12-14T09:00 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_team_tendencies | nfl-data | fresh | 26 | 2026-12-14T09:00 | 0.9 | 10 | 2002 | 2026 | yes |
| espn_nfl_coach_tendencies | nfl-data | fresh | 26 | 2026-12-14T09:00 | 0.9 | 10 | 2002 | 2026 | yes |
| nfl_rolling_windows | nfl-data | fresh | 26 | 2026-12-14T09:00 | 0.9 | 10 | 2002 | 2026 | yes |
| nba_player_impact | hoopR-nba-stats-data | fresh | 192 | 2026-12-14T09:00 | 0.9 | 8 | 1997 | 2027 | yes |
| espn_nfl_coach_careers | nfl-data | fresh | 1 | 2026-12-14T09:01 | 0.9 | 10 |  |  |  |
| nfl_paper_index_games | nfl-data | fresh | 29 | 2026-12-14T09:01 | 0.9 | 10 | 2002 | 2026 | yes |
| nhl_schedules | fastRhockey-nhl-data | fresh | 64 | 2026-12-14T09:29 | 0.9 | 8 | 2010 | 2027 | yes |
| cfb_schedules | cfbfastR-cfb-data | fresh | 80 | 2026-12-14T10:13 | 0.9 | 12 | 2001 | 2026 | yes |
| cfb_matchup_features | cfbfastR-cfb-data | fresh | 43 | 2026-12-14T10:16 | 0.9 | 12 | 2014 | 2026 | yes |
| nba_shot_value | hoopR-nba-stats-data | fresh | 189 | 2026-12-14T10:30 | 0.9 | 8 | 1997 | 2027 | yes |
| nba_tracking_value | hoopR-nba-stats-data | fresh | 45 | 2026-12-14T10:30 | 0.9 | 8 | 2014 | 2027 | yes |
| nba_playtype | hoopR-nba-stats-data | fresh | 39 | 2026-12-14T10:31 | 0.8 | 8 | 2016 | 2027 | yes |
| nba_play_context | hoopR-nba-stats-data | fresh | 375 | 2026-12-14T10:32 | 0.8 | 8 | 1997 | 2027 | yes |
| espn_mens_college_basketball_team_boxscores | hoopR-mbb-data | fresh | 79 | 2026-12-14T11:55 | 0.8 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_player_boxscores | hoopR-mbb-data | fresh | 79 | 2026-12-14T11:56 | 0.8 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_player_core | hoopR-mbb-data | fresh | 79 | 2026-12-14T12:14 | 0.8 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_schedules | hoopR-mbb-data | fresh | 88 | 2026-12-14T12:14 | 0.8 | 7 | 2002 | 2027 | yes |
| espn_mens_college_basketball_shots | hoopR-mbb-data | fresh | 74 | 2026-12-14T12:15 | 0.8 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_rosters | hoopR-mbb-data | fresh | 14 | 2026-12-14T12:16 | 0.8 | 7 | 2025 | 2027 | yes |
| ncaa_mbb_schedule | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-14T12:32 | 0.8 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_rosters | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-14T12:33 | 0.8 | 14 | 2010 | 2027 | yes |
| espn_mens_college_basketball_player_season_stats | hoopR-mbb-data | fresh | 80 | 2026-12-14T12:33 | 0.8 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_team_season_stats | hoopR-mbb-data | fresh | 80 | 2026-12-14T12:35 | 0.8 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_standings | hoopR-mbb-data | fresh | 80 | 2026-12-14T12:35 | 0.8 | 7 | 2003 | 2027 | yes |
| espn_nba_team_boxscores | hoopR-nba-data | fresh | 106 | 2026-12-14T12:38 | 0.8 | 8 | 1994 | 2027 | yes |
| espn_nba_player_boxscores | hoopR-nba-data | fresh | 106 | 2026-12-14T12:38 | 0.8 | 8 | 1994 | 2027 | yes |
| espn_nba_player_core | hoopR-nba-data | fresh | 106 | 2026-12-14T12:38 | 0.8 | 8 | 1994 | 2027 | yes |
| espn_mens_college_basketball_game_rosters | hoopR-mbb-data | fresh | 83 | 2026-12-14T12:39 | 0.8 | 7 | 2002 | 2027 | yes |
| espn_nba_schedules | hoopR-nba-data | fresh | 112 | 2026-12-14T12:39 | 0.8 | 8 | 1994 | 2027 | yes |
| espn_mens_college_basketball_officials | hoopR-mbb-data | fresh | 77 | 2026-12-14T12:39 | 0.8 | 7 | 2003 | 2027 | yes |
| espn_nba_rosters | hoopR-nba-data | fresh | 14 | 2026-12-14T12:39 | 0.8 | 8 | 2025 | 2027 | yes |
| espn_nba_player_season_stats | hoopR-nba-data | fresh | 107 | 2026-12-14T12:40 | 0.8 | 8 | 1994 | 2027 | yes |
| espn_nba_team_season_stats | hoopR-nba-data | fresh | 107 | 2026-12-14T12:40 | 0.8 | 8 | 1994 | 2027 | yes |
| espn_nba_standings | hoopR-nba-data | fresh | 83 | 2026-12-14T12:40 | 0.8 | 8 | 2002 | 2027 | yes |
| espn_nba_game_rosters | hoopR-nba-data | fresh | 107 | 2026-12-14T12:41 | 0.8 | 8 | 1994 | 2027 | yes |
| espn_nba_officials | hoopR-nba-data | fresh | 107 | 2026-12-14T12:41 | 0.8 | 8 | 1994 | 2027 | yes |
| ncaa_mbb_pbp | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-14T12:41 | 0.8 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_player_box | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-14T12:42 | 0.8 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_team_box | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-14T12:43 | 0.8 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_lineups | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-14T12:45 | 0.8 | 14 | 2010 | 2027 | yes |
| espn_mens_college_basketball_pbp | hoopR-mbb-data | fresh | 73 | 2026-12-14T12:47 | 0.8 | 7 | 2003 | 2027 | yes |
| ncaa_mbb_matchup_stints | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-14T12:47 | 0.8 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_possessions | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-14T12:48 | 0.8 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_shots | ncaa-mbb-hoops-data | fresh | 31 | 2026-12-14T12:50 | 0.8 | 14 | 2019 | 2027 | yes |
| nfl_ngs_schedules | nfl-ngs-data | fresh | 41 | 2026-12-14T12:51 | 0.8 | 10 | 2009 | 2026 | yes |
| nfl_ngs_passing | nfl-ngs-data | fresh | 27 | 2026-12-14T12:51 | 0.8 | 10 | 2016 | 2026 | yes |
| nfl_ngs_rushing | nfl-ngs-data | fresh | 27 | 2026-12-14T12:52 | 0.8 | 10 | 2016 | 2026 | yes |
| ncaa_wbb_schedule | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-14T12:52 | 0.8 | 14 | 2010 | 2027 | yes |
| nfl_ngs_receiving | nfl-ngs-data | fresh | 27 | 2026-12-14T12:52 | 0.8 | 10 | 2016 | 2026 | yes |
| nfl_ngs_statboard_leaders | nfl-ngs-data | fresh | 27 | 2026-12-14T12:52 | 0.8 | 10 | 2016 | 2026 | yes |
| nfl_ngs_leaders | nfl-ngs-data | fresh | 27 | 2026-12-14T12:53 | 0.8 | 10 | 2016 | 2026 | yes |
| ncaa_wbb_rosters | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-14T12:53 | 0.8 | 14 | 2010 | 2027 | yes |
| nfl_ngs_gamecenter_passers | nfl-ngs-data | fresh | 41 | 2026-12-14T12:54 | 0.8 | 10 | 2009 | 2026 | yes |
| nfl_ngs_gamecenter_rushers | nfl-ngs-data | fresh | 29 | 2026-12-14T12:54 | 0.8 | 10 | 2015 | 2026 | yes |
| nfl_ngs_gamecenter_receivers | nfl-ngs-data | fresh | 29 | 2026-12-14T12:54 | 0.8 | 10 | 2015 | 2026 | yes |
| nfl_ngs_gamecenter_pass_rushers | nfl-ngs-data | fresh | 27 | 2026-12-14T12:54 | 0.8 | 10 | 2016 | 2026 | yes |
| nfl_ngs_gamecenter_leaders | nfl-ngs-data | fresh | 27 | 2026-12-14T12:55 | 0.7 | 10 | 2016 | 2026 | yes |
| nfl_ngs_highlights | nfl-ngs-data | fresh | 23 | 2026-12-14T12:55 | 0.7 | 10 | 2018 | 2026 | yes |
| nfl_ngs_highlight_participation | nfl-ngs-data | fresh | 23 | 2026-12-14T13:00 | 0.7 | 10 | 2018 | 2026 | yes |
| ncaa_wbb_pbp | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-14T13:01 | 0.7 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_player_box | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-14T13:03 | 0.7 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_team_box | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-14T13:04 | 0.7 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_lineups | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-14T13:06 | 0.7 | 14 | 2010 | 2027 | yes |
| nfl_ngs_highlight_events | nfl-ngs-data | fresh | 23 | 2026-12-14T13:07 | 0.7 | 10 | 2018 | 2026 | yes |
| nfl_ngs_highlight_tracking | nfl-ngs-data | fresh | 14 | 2026-12-14T13:07 | 0.7 | 10 | 2018 | 2026 | yes |
| ncaa_wbb_matchup_stints | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-14T13:08 | 0.7 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_possessions | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-14T13:09 | 0.7 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_shots | ncaa-wbb-hoops-data | fresh | 31 | 2026-12-14T13:11 | 0.7 | 14 | 2019 | 2027 | yes |
| nba_stats_schedules | hoopR-nba-stats-data | fresh | 98 | 2026-12-14T15:17 | 0.7 | 8 | 1997 | 2027 | yes |
| nba_stats_pbp | hoopR-nba-stats-data | fresh | 94 | 2026-12-14T15:17 | 0.7 | 8 | 1997 | 2027 | yes |
| nba_stats_possessions | hoopR-nba-stats-data | fresh | 94 | 2026-12-14T15:17 | 0.7 | 8 | 1997 | 2027 | yes |
| nba_stats_game_lineups | hoopR-nba-stats-data | fresh | 94 | 2026-12-14T15:18 | 0.7 | 8 | 1997 | 2027 | yes |
| nba_stats_leaguedash | hoopR-nba-stats-data | fresh | 871 | 2026-12-14T15:21 | 0.6 | 8 | 1996 | 2027 | yes |
| nba_stats_synergy | hoopR-nba-stats-data | fresh | 830 | 2026-12-14T15:23 | 0.6 | 8 | 2016 | 2027 | yes |
| nba_stats_matchups | hoopR-nba-stats-data | fresh | 78 | 2026-12-14T15:23 | 0.6 | 8 | 2018 | 2027 | yes |
| nba_stats_hustle | hoopR-nba-stats-data | fresh | 94 | 2026-12-14T15:23 | 0.6 | 8 | 2016 | 2027 | yes |
| ncaa_mfb_schedule | ncaa-mfb-football-data | fresh | 46 | 2026-12-14T15:44 | 0.6 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_pbp | ncaa-mfb-football-data | fresh | 46 | 2026-12-14T15:45 | 0.6 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_pbp_cfbfastr | ncaa-mfb-football-data | fresh | 46 | 2026-12-14T15:45 | 0.6 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_team_stats | ncaa-mfb-football-data | fresh | 46 | 2026-12-14T15:45 | 0.6 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_player_stats | ncaa-mfb-football-data | fresh | 46 | 2026-12-14T15:45 | 0.6 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_drives | ncaa-mfb-football-data | fresh | 46 | 2026-12-14T15:46 | 0.6 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_officials | ncaa-mfb-football-data | fresh | 46 | 2026-12-14T15:46 | 0.6 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_linescore | ncaa-mfb-football-data | fresh | 46 | 2026-12-14T15:46 | 0.6 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_qa | ncaa-mfb-football-data | fresh | 60 | 2026-12-14T15:46 | 0.6 | 12 | 2013 | 2026 | yes |
| cfb_defense_vs_position | cfbfastR-cfb-data | fresh | 43 | 2026-12-14T16:55 | 0.6 | 12 | 2014 | 2026 | yes |
| espn_cfb_adv_position_group_usage | cfbfastR-cfb-data | fresh | 43 | 2026-12-14T16:58 | 0.6 | 12 | 2014 | 2026 | yes |
| espn_cfb_usage_position_groups | cfbfastR-cfb-data | fresh | 43 | 2026-12-14T17:01 | 0.6 | 12 | 2014 | 2026 | yes |
| nba_crosswalk | hoopR-nba-data | fresh | 241 | 2026-12-14T18:05 | 0.5 | 8 | 2002 | 2027 | yes |
| espn_cfb_adv_specialists | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T20:59 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_returning_production | cfbfastR-cfb-data | fresh | 25 | 2026-12-14T21:05 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_st_punters | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:08 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_st_punters | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:09 | 0.4 | 12 | 2004 | 2026 | yes |
| ncaa_mbb_rapm | ncaa-mbb-hoops-data | fresh | 55 | 2026-12-14T21:15 | 0.4 | 14 | 2011 | 2027 | yes |
| espn_cfb_pbp | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:18 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_team | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:19 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_passing | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:19 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_rushing | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:19 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_receiving | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:19 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_situational | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:20 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_team_gamelog | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:20 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_metric_curves | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:20 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_team_opponent_splits | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:20 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_team_tendencies | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:21 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_coach_tendencies | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:21 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_percentiles | cfbfastR-cfb-data | fresh | 85 | 2026-12-14T21:21 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_adjusted_breakdowns | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:22 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_special_teams_phase | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:22 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_rolling_windows | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:22 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_team_adjustment_ledger | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:22 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_ratings_weekly | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:24 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_player_usage | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:24 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_team_talent | cfbfastR-cfb-data | fresh | 25 | 2026-12-14T21:25 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_model_pbp | cfbfastR-cfb-data | fresh | 177 | 2026-12-14T21:25 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_ratings | cfbfastR-cfb-data | fresh | 74 | 2026-12-14T21:25 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_team_usage | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:25 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_drive_scripting | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:26 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_players | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:26 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_teams | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:27 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_drive_scripting | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:27 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_st_kickers | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:27 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_qa | cfbfastR-cfb-data | fresh | 96 | 2026-12-14T21:28 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_st_team | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:28 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_st_kickers | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:28 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_st_team | cfbfastR-cfb-data | fresh | 73 | 2026-12-14T21:29 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_coach_careers | cfbfastR-cfb-data | fresh | 7 | 2026-12-14T21:30 | 0.4 | 12 |  |  |  |
| cfb_paper_index_games | cfbfastR-cfb-data | fresh | 73 | 2026-12-15T02:33 | 0.2 | 12 | 2004 | 2026 | yes |
| cfb_player_war | cfbfastR-cfb-data | fresh | 77 | 2026-12-15T02:43 | 0.2 | 12 | 2004 | 2026 | yes |
| nba_stats_dunk_scores | hoopR-nba-stats-data | fresh | 11 | 2026-12-15T03:08 | 0.2 | 8 | 2025 | 2027 | yes |
| nba_stats_game_matchups | hoopR-nba-stats-data | fresh | 34 | 2026-12-15T03:08 | 0.2 | 8 | 2018 | 2027 | yes |
| nba_stats_game_report_moments | hoopR-nba-stats-data | fresh | 5 | 2026-12-15T03:08 | 0.2 | 8 | 2027 | 2027 | yes |
| nba_stats_game_report_shots | hoopR-nba-stats-data | fresh | 5 | 2026-12-15T03:08 | 0.2 | 8 | 2027 | 2027 | yes |
| nba_stats_game_report_spotlights | hoopR-nba-stats-data | fresh | 5 | 2026-12-15T03:08 | 0.2 | 8 | 2027 | 2027 | yes |
| nba_stats_game_rosters | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:09 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_gravity | hoopR-nba-stats-data | fresh | 8 | 2026-12-15T03:09 | 0.2 | 8 | 2026 | 2027 | yes |
| nba_stats_handle_scores | hoopR-nba-stats-data | fresh | 8 | 2026-12-15T03:09 | 0.2 | 8 | 2026 | 2027 | yes |
| nba_stats_injury_report | hoopR-nba-stats-data | fresh | 29 | 2026-12-15T03:09 | 0.2 | 8 | 2019 | 2027 | yes |
| nba_stats_leverage | hoopR-nba-stats-data | fresh | 8 | 2026-12-15T03:09 | 0.2 | 8 | 2026 | 2027 | yes |
| nba_stats_lineups | hoopR-nba-stats-data | fresh | 64 | 2026-12-15T03:10 | 0.2 | 8 | 2008 | 2027 | yes |
| nba_stats_metric_curves | hoopR-nba-stats-data | fresh | 95 | 2026-12-15T03:10 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_officials | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:10 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_player_boxscores | hoopR-nba-stats-data | fresh | 106 | 2026-12-15T03:10 | 0.2 | 8 | 1994 | 2027 | yes |
| nba_stats_player_game_logs | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:10 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_player_season_stats | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:11 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_rolling_windows | hoopR-nba-stats-data | fresh | 95 | 2026-12-15T03:11 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_rosters | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:11 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_shot_quality | hoopR-nba-stats-data | fresh | 8 | 2026-12-15T03:11 | 0.2 | 8 | 2026 | 2027 | yes |
| nba_stats_shots | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:12 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_standings | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:12 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_team_boxscores | hoopR-nba-stats-data | fresh | 106 | 2026-12-15T03:12 | 0.2 | 8 | 1994 | 2027 | yes |
| nba_stats_team_game_logs | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:12 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_team_season_stats | hoopR-nba-stats-data | fresh | 97 | 2026-12-15T03:12 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_zone_defense | hoopR-nba-stats-data | fresh | 8 | 2026-12-15T03:13 | 0.2 | 8 | 2026 | 2027 | yes |
| cfbfastR_cfb_pbp | cfbfastR-data | fresh | 54 | 2026-12-15T03:19 | 0.1 | 12 | 2014 | 2026 | yes |
| espn_nba_pbp | hoopR-nba-data | fresh | 82 | 2026-12-15T03:21 | 0.1 | 8 | 2002 | 2027 | yes |
| espn_nba_shots | hoopR-nba-data | fresh | 83 | 2026-12-15T03:22 | 0.1 | 8 | 2002 | 2027 | yes |
| espn_womens_college_basketball_team_boxscores | wehoop-wbb-data | fresh | 76 | 2026-12-15T03:45 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_player_boxscores | wehoop-wbb-data | fresh | 76 | 2026-12-15T03:47 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_player_core | wehoop-wbb-data | fresh | 76 | 2026-12-15T03:48 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_schedules | wehoop-wbb-data | fresh | 91 | 2026-12-15T03:48 | 0.1 | 7 | 2001 | 2027 | yes |
| espn_womens_college_basketball_shots | wehoop-wbb-data | fresh | 77 | 2026-12-15T03:49 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_rosters | wehoop-wbb-data | fresh | 11 | 2026-12-15T03:49 | 0.1 | 7 | 2026 | 2027 | yes |
| espn_womens_college_basketball_player_season_stats | wehoop-wbb-data | fresh | 59 | 2026-12-15T03:50 | 0.1 | 7 | 2010 | 2027 | yes |
| espn_womens_college_basketball_team_season_stats | wehoop-wbb-data | fresh | 58 | 2026-12-15T03:51 | 0.1 | 7 | 2010 | 2027 | yes |
| espn_womens_college_basketball_standings | wehoop-wbb-data | fresh | 86 | 2026-12-15T03:51 | 0.1 | 7 | 2001 | 2027 | yes |
| espn_womens_college_basketball_game_rosters | wehoop-wbb-data | fresh | 77 | 2026-12-15T03:52 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_officials | wehoop-wbb-data | fresh | 47 | 2026-12-15T03:52 | 0.1 | 7 | 2014 | 2027 | yes |
| wbb_crosswalk | wehoop-wbb-data | fresh | 175 | 2026-12-15T03:56 | 0.1 | 7 | 2002 | 2027 | yes |
| espn_womens_college_basketball_pbp | wehoop-wbb-data | fresh | 76 | 2026-12-15T04:00 | 0.1 | 7 | 2004 | 2027 | yes |
| mbb_crosswalk | hoopR-mbb-data | fresh | 223 | 2026-12-15T04:24 | 0.1 | 7 | 2002 | 2027 | yes |
| cfb_league_averages | cfbfastR-cfb-data | fresh | 73 | 2026-12-15T05:39 | 0.1 | 12 | 2004 | 2026 | yes |
| cfb_team_summaries_weekly | cfbfastR-cfb-data | fresh | 73 | 2026-12-15T05:39 | 0.1 | 12 | 2004 | 2026 | yes |
| espn_cfb_passing | cfbfastR-cfb-data | fresh | 85 | 2026-12-15T05:39 | 0.1 | 12 | 2004 | 2026 | yes |
| espn_cfb_receiving | cfbfastR-cfb-data | fresh | 85 | 2026-12-15T05:39 | 0.1 | 12 | 2004 | 2026 | yes |
| espn_cfb_rushing | cfbfastR-cfb-data | fresh | 85 | 2026-12-15T05:39 | 0.1 | 12 | 2004 | 2026 | yes |
| espn_cfb_team_summaries | cfbfastR-cfb-data | fresh | 85 | 2026-12-15T05:40 | 0.1 | 12 | 2004 | 2026 | yes |
| pwhl_pbp | fastRhockey-pwhl-data | fresh | 17 | 2026-12-15T05:46 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_shifts | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:46 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_skater_boxscores | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:47 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_goalie_boxscores | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:47 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_team_boxscores | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:47 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_game_info | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:47 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_game_rosters | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:47 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_scoring_summary | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:47 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_penalty_summary | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:47 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_three_stars | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:47 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_officials | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:48 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_shots_by_period | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:48 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_player_boxscores | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:48 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_rosters | fastRhockey-pwhl-data | fresh | 16 | 2026-12-15T05:48 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_schedules | fastRhockey-pwhl-data | fresh | 22 | 2026-12-15T05:48 | 0.0 | 10 | 2024 | 2027 | yes |
| nfl_rosters | nfl-data | fresh | 29 | 2026-12-15T05:52 | 0.0 | 10 | 2002 | 2026 | yes |
| nfl_players | nfl-data | fresh | 5 | 2026-12-15T05:53 | 0.0 | 10 |  |  |  |
| nfl_player_stats | nfl-data | fresh | 5 | 2026-12-15T05:54 | 0.0 | 10 |  |  |  |
| nfl_team_stats | nfl-data | fresh | 5 | 2026-12-15T05:54 | 0.0 | 10 |  |  |  |
| nfl_espn_qbr | nfl-data | fresh | 6 | 2026-12-15T05:58 | 0.0 | 10 |  |  |  |

## Producers

One row per repo that publishes to `sportsdataverse-data` (config: `producers.json`). `data updated` and `through season` follow the play-by-play tags; `any tag updated` is the newest asset across all of the producer's tags. `idle` = out of season, never an alarm. The last four columns count tag-level problems (detail under Tag problems); they sit beside `state` and never change it.

| repo | state | in season | data updated | any tag updated | through season | update workflows | stale tags | empty tags | season gaps | harness ERRORs |
|---|---|---|---|---|---|---|---|---|---|---|
| [cfbfastR-cfb-data](https://github.com/sportsdataverse/cfbfastR-cfb-data) | fresh | yes | 2026-12-14 | 2026-12-15 | 2026 | `daily_cfb.yml` success 2026-09-29<br>`cfb_ratings_cron.yml` success 2026-12-11<br>`cfb_fpi_weekly.yml` success 2026-12-14<br>`cfb_recruiting_proj_cron.yml` failure 2026-12-05<br>`cfb_model_pipeline.yml` success 2026-11-04<br>`espn_daily_snapshots.yml` success 2026-12-14 | 2 | 0 | 1 | 16 |
| [cfbfastR-data](https://github.com/sportsdataverse/cfbfastR-data) | fresh | yes | 2026-12-15 | 2026-12-15 | 2026 | `daily_cfb.yml` success 2026-12-15 | 0 | 0 | 0 | 0 |
| [ncaa-mfb-football-data](https://github.com/sportsdataverse/ncaa-mfb-football-data) | fresh | yes | 2026-12-14 | 2026-12-14 | 2026 | `daily_ncaa_mfb_data.yml` success 2026-12-14 | 1 | 0 | 0 | 0 |
| [nfl-data](https://github.com/sportsdataverse/nfl-data) | fresh | yes | 2026-12-14 | 2026-12-15 | 2026 | `espn_nfl_cron.yml` success 2026-12-14<br>`nfl_pbp_cron.yml` success 2026-12-14<br>`nfl_ratings_weekly.yml` success 2026-12-11<br>`nfl_rosters_players_cron.yml` success 2026-12-15<br>`nfl_model_pipeline.yml` success 2026-11-04 | 0 | 0 | 0 | 1 |
| [nfl-ngs-data](https://github.com/sportsdataverse/nfl-ngs-data) | fresh | yes | 2026-12-14 | 2026-12-14 | 2026 | `daily_ngs.yml` success 2026-12-14 | 0 | 0 | 0 | 0 |
| [hoopR-mbb-data](https://github.com/sportsdataverse/hoopR-mbb-data) | fresh | yes | 2026-12-14 | 2026-12-15 | 2027 | `daily_mbb.yml` success 2026-12-15<br>`mbb_models_cron.yml` success 2026-12-14 | 0 | 0 | 0 | 0 |
| [ncaa-mbb-hoops-data](https://github.com/sportsdataverse/ncaa-mbb-hoops-data) | fresh | yes | 2026-12-14 | 2026-12-14 | 2027 | `ncaa_mbb_models.yml` success 2026-11-04 | 1 | 0 | 1 | 0 |
| [hoopR-nba-data](https://github.com/sportsdataverse/hoopR-nba-data) | fresh | yes | 2026-12-15 | 2026-12-15 | 2027 | `daily_nba.yml` success 2026-12-15 | 0 | 0 | 0 | 0 |
| [hoopR-nba-stats-data](https://github.com/sportsdataverse/hoopR-nba-stats-data) | fresh | yes | 2026-12-14 | 2026-12-15 | 2027 | `daily_nba_stats.yml` success 2026-12-15<br>`nba_models.yml` failure 2026-11-04<br>`annual_nba_stats_draft.yml` success 2026-10-12 | 0 | 0 | 0 | 0 |
| [wehoop-wbb-data](https://github.com/sportsdataverse/wehoop-wbb-data) | fresh | yes | 2026-12-15 | 2026-12-15 | 2027 | `daily_wbb.yml` success 2026-12-15<br>`weekly_wbb.yml` success 2026-12-13<br>`wbb_models_cron.yml` success 2026-12-14 | 0 | 0 | 0 | 0 |
| [ncaa-wbb-hoops-data](https://github.com/sportsdataverse/ncaa-wbb-hoops-data) | fresh | yes | 2026-12-14 | 2026-12-14 | 2027 | `ncaa_wbb_models.yml` no runs | 2 | 0 | 2 | 0 |
| [wehoop-wnba-data](https://github.com/sportsdataverse/wehoop-wnba-data) | idle | no | 2026-12-12 | 2026-12-13 | 2026 | `daily_wnba.yml` success 2026-12-15<br>`weekly_wnba.yml` success 2026-12-13<br>`annual_wnba_draft.yml` success 2026-05-30 | 0 | 0 | 0 | 0 |
| [wehoop-wnba-stats-data](https://github.com/sportsdataverse/wehoop-wnba-stats-data) | idle | no | 2026-12-11 | 2026-12-13 | 2026 | `daily_wnba_stats.yml` success 2026-12-13<br>`wnba_models.yml` no runs<br>`annual_wnba_stats_draft.yml` success 2026-05-30 | 0 | 0 | 0 | 0 |
| [fastRhockey-nhl-data](https://github.com/sportsdataverse/fastRhockey-nhl-data) | fresh | yes | 2026-12-14 | 2026-12-14 | 2027 | `daily_nhl_python.yml` disabled 2026-07-22<br>`nhl_model_pipeline.yml` failure 2026-11-12 | 1 | 0 | 0 | 0 |
| [fastRhockey-pwhl-data](https://github.com/sportsdataverse/fastRhockey-pwhl-data) | fresh | yes | 2026-12-15 | 2026-12-15 | 2027 | `daily_pwhl_python.yml` success 2026-12-15<br>`pwhl_xg_cron.yml` success 2026-12-14 | 1 | 0 | 1 | 0 |
| [baseballr-data](https://github.com/sportsdataverse/baseballr-data) | idle | no | 2026-12-05 | 2026-12-12 | 2026 | `mlb_models_cron.yml` success 2026-12-12 | 0 | 0 | 0 | 0 |
| [sdv-reference-data](https://github.com/sportsdataverse/sdv-reference-data) | fresh | yes | 2026-11-30 | 2026-11-30 | 2027 | — | 0 | 0 | 0 | 0 |

## Tag problems

Stale, empty and behind-the-current-season tags on the hub, and the open validation-harness ERRORs (`validation:drift` issues). A fresh producer can hide any of them.

| problem | tag | producer | newest asset | age (d) | window (d) | through season |
|---|---|---|---|---|---|---|
| stale | cfb_recruiting_proj | cfbfastR-cfb-data | 2026-08-06 | 130.9 | 12 | 2025 |
| behind the current season | cfb_recruiting_proj | cfbfastR-cfb-data | 2026-08-06 | 130.9 | 12 | 2025 |
| stale | ncaa_mbb_rapm_within_team | ncaa-mbb-hoops-data | 2026-08-24 | 113.2 | 14 | 2026 |
| behind the current season | ncaa_mbb_rapm_within_team | ncaa-mbb-hoops-data | 2026-08-24 | 113.2 | 14 | 2026 |
| stale | ncaa_wbb_rapm_within_team | ncaa-wbb-hoops-data | 2026-08-24 | 113.2 | 14 | 2026 |
| behind the current season | ncaa_wbb_rapm_within_team | ncaa-wbb-hoops-data | 2026-08-24 | 113.2 | 14 | 2026 |
| stale | ncaa_wbb_rapm | ncaa-wbb-hoops-data | 2026-08-24 | 112.9 | 14 | 2026 |
| behind the current season | ncaa_wbb_rapm | ncaa-wbb-hoops-data | 2026-08-24 | 112.9 | 14 | 2026 |
| stale | pwhl_shootout | fastRhockey-pwhl-data | 2026-10-08 | 67.7 | 10 | 2026 |
| behind the current season | pwhl_shootout | fastRhockey-pwhl-data | 2026-10-08 | 67.7 | 10 | 2026 |
| stale | ncaa_mfb_rosters | ncaa-mfb-football-data | 2026-10-27 | 48.6 | 12 | 2026 |
| stale | cfb_recruits | cfbfastR-cfb-data | 2026-12-02 | 12.6 | 12 | 2026 |
| stale | nhl_pregame_snapshots | fastRhockey-nhl-data | 2026-12-03 | 11.9 | 8 | 2027 |

| harness issue | dataset | ERRORs | producer | updated |
|---|---|---|---|---|
| [sportsdataverse-py#415](https://github.com/sportsdataverse/sportsdataverse-py/issues/415) | cfb_model_pbp | 16 | cfbfastR-cfb-data | 2026-12-08 |
| [sportsdataverse-py#415](https://github.com/sportsdataverse/sportsdataverse-py/issues/415) | nfl_model_pbp | 1 | nfl-data | 2026-12-08 |

## Coverage: cron windows vs season

Public `schedule:` crons of each producer's update workflows, checked over the current (or last) season window: `longest gap` is the most days the season goes without a scheduled run. `drift` = a gap longer than the producer's window, so data cannot stay fresh on schedule alone; `no_public_cron` = nothing scheduled in public; `off_github` = publishing is driven partly or fully from outside public crons (reason shown), so this check vouches for nothing there; the public gap is still shown. A producer whose public crons are held to part of the season has its window shown. `unknown` = the workflows could not be read. Blind spots, so green does not overclaim: droplet (sdv-orch) crons and repository_dispatch chains are not read; season rollover (sdv-orch season_expr past season_max) is not checked; sdv-orch schedule_active flags are not checked.

| producer | in season | cron window | window (d) | longest gap (d) | gap | crons from |
|---|---|---|---|---|---|---|
| cfbfastR-cfb-data | yes | off_github | 12 | 1 | 2027-01-21 → 2027-01-22 | cfb_fpi_weekly.yml<br>cfb_model_pipeline.yml<br>cfb_recruiting_proj_cron.yml<br>espn_daily_snapshots.yml<br>off GitHub: a droplet cron publishes after each cfbfastR-cfb-raw scrape (daily_cfb.yml is a manual fallback) |
| cfbfastR-data | yes | ok | 12 | 8 | 2026-08-27 → 2026-09-05 | daily_cfb.yml |
| ncaa-mfb-football-data | yes | off_github | 12 |  |  | —<br>off GitHub: dispatched by ncaa-mfb-football-raw after each scrape |
| nfl-data | yes | ok | 10 | 1 | 2027-01-27 → 2027-01-28 | espn_nfl_cron.yml<br>nfl_model_pipeline.yml<br>nfl_pbp_cron.yml<br>nfl_ratings_weekly.yml<br>nfl_rosters_players_cron.yml |
| nfl-ngs-data | yes | ok | 10 | 1 | 2027-02-16 → 2027-02-17 | daily_ngs.yml |
| hoopR-mbb-data | yes | ok | 7 | 1 | 2027-04-07 → 2027-04-08 | daily_mbb.yml<br>mbb_models_cron.yml |
| ncaa-mbb-hoops-data | yes | off_github | 14 | 156 | 2026-11-03 → 2027-04-08 | ncaa_mbb_models.yml<br>off GitHub: season builds come from ncaa-mbb-hoops-raw (stats.ncaa.org, scraped on the droplet) |
| hoopR-nba-data | yes | ok | 8 | 1 | 2027-06-24 → 2027-06-25 | daily_nba.yml |
| hoopR-nba-stats-data | yes | off_github | 8 | 1 | 2027-06-24 → 2027-06-25 | annual_nba_stats_draft.yml<br>daily_nba_stats.yml<br>off GitHub: the droplet runs the compile + publish processor (daily_nba_stats.yml is its CI twin) |
| wehoop-wbb-data | yes | ok | 7 | 1 | 2027-04-07 → 2027-04-08 | daily_wbb.yml<br>wbb_models_cron.yml<br>weekly_wbb.yml |
| ncaa-wbb-hoops-data | yes | off_github | 14 | 156 | 2026-11-03 → 2027-04-08 | ncaa_wbb_models.yml<br>off GitHub: season builds come from ncaa-wbb-hoops-raw (stats.ncaa.org, scraped on the droplet) |
| wehoop-wnba-data | no | off_github | 7 | 7 | 2026-10-11 → 2026-10-18 | annual_wnba_draft.yml<br>daily_wnba.yml<br>weekly_wnba.yml<br>off GitHub: dispatched by wehoop-wnba-raw's droplet run |
| wehoop-wnba-stats-data | no | off_github | 7 | 165 | 2026-05-08 → 2026-10-20 | annual_wnba_stats_draft.yml<br>off GitHub: daily_wnba_stats.yml runs on repository_dispatch from wehoop-wnba-stats-raw's cron |
| fastRhockey-nhl-data | yes | off_github | 8 | 260 | 2026-10-07 → 2027-06-24 | nhl_model_pipeline.yml<br>off GitHub: sdv-orch on the droplet runs the Python processor (daily_nhl_python.yml is its CI twin) |
| fastRhockey-pwhl-data | yes | ok | 10 | 1 | 2027-05-30 → 2027-05-31 | daily_pwhl_python.yml<br>pwhl_xg_cron.yml |
| baseballr-data | no | ok (public 03-26–11-02) | 7 | 5 | 2026-03-26 → 2026-04-01 | mlb_models_cron.yml<br>off GitHub: college baseball comes from the sdv-orch stage 07 producer on the droplet |
| sdv-reference-data | yes | off_github | 400 |  |  | —<br>off GitHub: manual: scripts/run_pipeline.sh |

First run of the coverage diff: no previous problem list to compare with.

## Red default-branch workflows

| repo | workflow | conclusion | last run | age (d) |
|---|---|---|---|---|
| BillPetti/baseballr | R-CMD-check | failure | [run](https://github.com/BillPetti/baseballr/actions/runs/48939284884) | 3.0 |
| sportsdataverse/cfb4th | R-hub | cancelled | [run](https://github.com/sportsdataverse/cfb4th/actions/runs/48930489645) | 3.1 |
| sportsdataverse/cfbfastR | R-hub | cancelled | [run](https://github.com/sportsdataverse/cfbfastR/actions/runs/48926919845) | 3.1 |
| sportsdataverse/cfbfastR-cfb-data | CFB Recruiting Projections | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-data/actions/runs/47561247014) | 9.5 |
| sportsdataverse/cfbfastR-cfb-data | tests | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-data/actions/runs/49473898916) | 0.0 |
| sportsdataverse/cfbfastR-cfb-raw | Scrape CFB Raw Data | cancelled | [run](https://github.com/sportsdataverse/cfbfastR-cfb-raw/actions/runs/33256748632) | 107.7 |
| sportsdataverse/cfbfastR-cfb-raw | orphan-scripts | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-raw/actions/runs/49068313107) | 2.1 |
| sportsdataverse/fastRhockey | R-hub | cancelled | [run](https://github.com/sportsdataverse/fastRhockey/actions/runs/48912954703) | 3.2 |
| sportsdataverse/fastRhockey | urlchecker | failure | [run](https://github.com/sportsdataverse/fastRhockey/actions/runs/46870955914) | 12.8 |
| sportsdataverse/fastRhockey-nhl-data | NHL xG Model Pipeline | failure | [run](https://github.com/sportsdataverse/fastRhockey-nhl-data/actions/runs/43147042866) | 33.2 |
| sportsdataverse/hoopR-nba-stats-data | NBA Model Datasets | failure | [run](https://github.com/sportsdataverse/hoopR-nba-stats-data/actions/runs/41791350576) | 41.0 |
| sportsdataverse/hoopR-nba-stats-data | orphan-scripts | failure | [run](https://github.com/sportsdataverse/hoopR-nba-stats-data/actions/runs/49166700666) | 1.4 |
| sportsdataverse/ncaa-wbb-hoops-raw | orphan-scripts | failure | [run](https://github.com/sportsdataverse/ncaa-wbb-hoops-raw/actions/runs/48698567884) | 4.2 |
| sportsdataverse/sdvmodels | pkgdown | cancelled | [run](https://github.com/sportsdataverse/sdvmodels/actions/runs/45522579185) | 20.2 |
| sportsdataverse/sdvmodels | test-coverage | cancelled | [run](https://github.com/sportsdataverse/sdvmodels/actions/runs/45522578899) | 20.2 |
| sportsdataverse/sportsdataverse-R | pkgdown | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-R/actions/runs/45522610199) | 20.2 |
| sportsdataverse/sportsdataverse-R | test-coverage | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-R/actions/runs/45522610121) | 20.2 |
| sportsdataverse/sportsdataverse-js | Live smoke | failure | [run](https://github.com/sportsdataverse/sportsdataverse-js/actions/runs/49482208468) | 0.0 |
| sportsdataverse/sportsdataverse-py | live tests | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/46370696734) | 15.0 |
| sportsdataverse/sportsdataverse-py | live-tests-cron | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/49185019890) | 1.3 |
| sportsdataverse/sportypy | docs-deploy | cancelled | [run](https://github.com/sportsdataverse/sportypy/actions/runs/47776001526) | 8.0 |
| sportsdataverse/wehoop-wnba-data | Weekly R/Python Output Parity | failure | [run](https://github.com/sportsdataverse/wehoop-wnba-data/actions/runs/49473626631) | 0.0 |

## Open PRs (most idle first)

| repo | PR | author | age (d) | idle (d) | draft |
|---|---|---|---|---|---|
| sportsdataverse/sportyR | [#42](https://github.com/sportsdataverse/sportyR/pull/42) first push - bwf specification for badminton court | AimanFariz | 569.1 | 54.0 |  |
| BillPetti/baseballr | [#460](https://github.com/BillPetti/baseballr/pull/460) docs: show how to count tracked Statcast pitches per game | mgranados1525 | 10.4 | 9.9 |  |
| saiemgilani/game-on-paper-app | [#597](https://github.com/saiemgilani/game-on-paper-app/pull/597) feat(basketball): publish the NBA and the NBA Cup page (owner go requi | saiemgilani | 12.8 | 9.8 |  |
| saiemgilani/game-on-paper-app | [#596](https://github.com/saiemgilani/game-on-paper-app/pull/596) feat(basketball): promote the 31 batch 1 section flags (owner go requi | saiemgilani | 12.8 | 9.8 |  |
| saiemgilani/game-on-paper-app | [#595](https://github.com/saiemgilani/game-on-paper-app/pull/595) feat(basketball): make the four basketball leagues public (owner go re | saiemgilani | 12.8 | 9.8 |  |
| sportsdataverse/sportypy | [#13](https://github.com/sportsdataverse/sportypy/pull/13) fix: boundary filtering for constrained statistical plots | bensynapse | 92.7 | 8.0 |  |
| sportsdataverse/sdvplot | [#194](https://github.com/sportsdataverse/sdvplot/pull/194) docs(tutorials): weekly refresh of executed notebook pages and home fi | github-actions[bot] | 7.2 | 7.2 |  |
| sportsdataverse/sportsdataverse-js | [#150](https://github.com/sportsdataverse/sportsdataverse-js/pull/150) chore(vendor): sync sdv-py codegen YAML to cb6002c6a3 | github-actions[bot] | 7.1 | 7.1 |  |
| saiemgilani/game-on-paper-app | [#786](https://github.com/saiemgilani/game-on-paper-app/pull/786) feat(flags): promote nfl-turnover-luck and nfl-situational to on [held | saiemgilani | 3.1 | 3.1 | y |
| saiemgilani/game-on-paper-app | [#599](https://github.com/saiemgilani/game-on-paper-app/pull/599) docs(changelog): football batch 3 and the basketball launch (DRAFT, me | saiemgilani | 12.3 | 3.1 | y |
| saiemgilani/game-on-paper-app | [#835](https://github.com/saiemgilani/game-on-paper-app/pull/835) build(deps): bump the npm-minor-and-patch group in /astro with 12 upda | dependabot[bot] | 1.7 | 1.7 |  |
| saiemgilani/game-on-paper-app | [#834](https://github.com/saiemgilani/game-on-paper-app/pull/834) build(deps): update sentry-sdk[flask] requirement from >=3.0.2 to >=3. | dependabot[bot] | 1.7 | 1.7 |  |
| saiemgilani/game-on-paper-app | [#833](https://github.com/saiemgilani/game-on-paper-app/pull/833) build(deps): update psycopg[binary] requirement from >=3.3.9 to >=3.3. | dependabot[bot] | 1.7 | 1.7 |  |
| sportsdataverse/sdvplot-js | [#120](https://github.com/sportsdataverse/sdvplot-js/pull/120) fix(sdvplot): require sporty 0.3 for NBA shot maps | kkytmkmmk | 1.0 | 1.0 |  |
| sportsdataverse/hoopR | [#307](https://github.com/sportsdataverse/hoopR/pull/307) feat(cbbd): CBBD 1.33.0 — 3 new wrappers, 0 drift params | saiemgilani | 0.8 | 0.8 |  |
| sportsdataverse/sdvplot | [#197](https://github.com/sportsdataverse/sdvplot/pull/197) build(deps): bump the python-deps group across 1 directory with 6 upda | dependabot[bot] | 0.4 | 0.4 |  |
| sportsdataverse/sdvplot | [#192](https://github.com/sportsdataverse/sdvplot/pull/192) build(deps): bump the actions group across 1 directory with 2 updates | dependabot[bot] | 7.4 | 0.4 |  |
| sportsdataverse/hoopR | [#309](https://github.com/sportsdataverse/hoopR/pull/309) feat(load_models): NBA shot value, tracking, playtype and play-context | saiemgilani | 0.0 | 0.0 |  |
| sportsdataverse/wehoop | [#146](https://github.com/sportsdataverse/wehoop/pull/146) feat(load_models): WNBA current impact, shot value and playtype impact | saiemgilani | 0.0 | 0.0 |  |
| sportsdataverse/cfbfastR | [#243](https://github.com/sportsdataverse/cfbfastR/pull/243) fix(pbp): clause-anchored rush_direction; load_cfb_pbp release note; E | saiemgilani | 0.0 | 0.0 |  |

## Open issues

Stale = unassigned with no update for at least 7 days.

| repo | open issues | stale unassigned |
|---|---|---|
| sportsdataverse/sportsdataverse-py | 13 | 9 |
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
| sportsdataverse/hoopR | 3 | 2 |
| sportsdataverse/.github | 5 | 2 |
| sportsdataverse/softballR | 2 | 2 |
| sportsdataverse/wehoop-wnba-stats-data | 2 | 2 |
| sportsdataverse/nfl-data | 2 | 2 |
| sportsdataverse/sportsdataverse-js | 2 | 1 |
| sportsdataverse/cfbfastR | 2 | 1 |
| sportsdataverse/cfbfastR-data | 1 | 1 |
| sportsdataverse/sportsdataverse-R | 1 | 1 |
| sportsdataverse/fastRhockey | 1 | 1 |
| sportsdataverse/sportypy | 1 | 1 |
| sportsdataverse/baseballr-data | 1 | 1 |
| sportsdataverse/softballR-data | 1 | 1 |
| sportsdataverse/sdvmodels | 1 | 1 |
| sportsdataverse/hoopR-nba-stats-raw | 2 | 1 |
| sportsdataverse/ncaa-wbb-hoops-data | 1 | 1 |
| sportsdataverse/ncaa-mbb-hoops-data | 2 | 1 |
| sportsdataverse/ncaa-mfb-football-data | 1 | 1 |
| sportsdataverse/sdvplot | 1 | 1 |
| sportsdataverse/sdvplot-js | 1 | 1 |
| sportsdataverse/sdv-reference-data | 1 | 0 |
| saiemgilani/game-on-paper-app | 3 | 0 |

## Release-asset freshness (data producers)

| repo | latest tag | releases | newest asset | age (d) | last push (d) |
|---|---|---|---|---|---|
| sportsdataverse/hoopR-nba-stats-raw | nba-stats-raw-json | 1 | 2026-10-11T15:55 | 64.6 | 0.7 |
| sportsdataverse/wehoop-wnba-stats-raw | wnba-stats-raw-json | 1 | 2026-07-29T21:35 | 138.4 | 2.0 |
| sportsdataverse/amf-location-data | amf_tracking_parquet | 2 | 2024-11-18T08:20 | 756.9 | 4.2 |
| sportsdataverse/sportsdataverse-data | wnba_shot_value | 427 | 2026-12-15T05:58 | 0.0 | 1.0 |
| sportsdataverse/cfbfastR-cfb-data | espn_cfb_team_box | 19 |  | None | 0.0 |

## Package repos — latest release

| repo | latest tag | published | last push (d) |
|---|---|---|---|
| BillPetti/baseballr | v2.0.0 | 2026-08-27 | 3.8 |
| sportsdataverse/cfb4th | model_archive | 2026-10-09 | 0.1 |
| sportsdataverse/cfbfastR | v3.0.0 | 2026-08-27 | 0.0 |
| sportsdataverse/cfbseedR | v0.3.0 | 2026-11-30 | 0.2 |
| sportsdataverse/fastRhockey | v1.0.0 | 2026-08-27 | 0.2 |
| sportsdataverse/hoopR | v3.1.0 | 2026-08-27 | 0.0 |
| sportsdataverse/oddsapiR | v1.0.1 | 2026-08-28 | 0.2 |
| sportsdataverse/sdv-data-api | api-v1.0.0 | 2026-12-12 | 3.2 |
| sportsdataverse/sdvplot | v0.3.0 | 2026-12-07 | 0.2 |
| sportsdataverse/sdvplot-js | @sportsdataverse/sporty@0.3.0 | 2026-12-07 | 0.2 |
| sportsdataverse/sdvplotR | sdvplotr_infrastructure | 2026-09-26 | 0.2 |
| sportsdataverse/sportsdataverse-js | v4.0.0 | 2026-10-09 | 0.0 |
| sportsdataverse/sportsdataverse-py | v0.2.0 | 2026-12-11 | 0.0 |
| sportsdataverse/sportyR | v2.4.6 | 2026-11-30 | 0.2 |
| sportsdataverse/sportypy | v1.3.0 | 2026-12-07 | 0.2 |
| sportsdataverse/wehoop | v3.0.0 | 2026-08-27 | 0.0 |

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

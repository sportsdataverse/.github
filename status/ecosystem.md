# SportsDataverse ecosystem status

_80 public repos · generated 2026-12-21T19:18Z by `.github/workflows/ecosystem-status.yml` · machine-readable twins: `ecosystem.json`, `summary.json` · badges: `badges/`._

**Coverage:** 14/17 producers in season · 11 stale tags · 0 empty tags · 6 behind the season · 0 cron gaps · 0 with no public cron · 10 publishing partly or fully off GitHub (not checked) · 0 cron windows unknown · 17 harness ERRORs · 0 new, 1 cleared since the last run · droplet (sdv-orch 2026-12-21): 0 rollover gaps · 0 inactive in season · 0 droplet cron gaps · 0 unknown · not checked: repository_dispatch chains, droplet crons for sdv-reference-data, season rollover for nba_stats, nhl_pregame, warehouse, wnba_stats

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

498 tags on `sportsdataverse/sportsdataverse-data`, stalest first (tags with no assets last). `producer` comes from `producers.json`; `first season` / `through season` are the oldest / newest season year in the tag's asset names (SDV end-year convention). `state` is per tag, on the producer's season window and the tag's `window (d)`: stale (including a tag with nothing since the season opened, once its window has passed), empty, idle (off-season), snapshot (a one-off pre-rebuild copy) or unwatched (no producer, a window of null for annual and on-retrain outputs, or another league's snapshot). `current season` is no when the tag lacks the season its producer's play-by-play has reached.

| tag | producer | state | assets | newest asset | age (d) | window (d) | first season | through season | current season |
|---|---|---|---|---|---|---|---|---|---|
| cfb_recruiting_proj | cfbfastR-cfb-data | stale | 11 | 2026-08-06T08:07 | 137.5 | 12 | 2016 | 2025 | **no** |
| ncaa_mbb_rapm_within_team | ncaa-mbb-hoops-data | stale | 55 | 2026-08-24T02:01 | 119.7 | 14 | 2010 | 2026 | **no** |
| ncaa_wbb_rapm_within_team | ncaa-wbb-hoops-data | stale | 55 | 2026-08-24T02:04 | 119.7 | 14 | 2010 | 2026 | **no** |
| ncaa_wbb_rapm | ncaa-wbb-hoops-data | stale | 52 | 2026-08-24T08:32 | 119.4 | 14 | 2011 | 2026 | **no** |
| cfb_team_info | cfbfastR-cfb-data | unwatched | 52 | 2026-08-27T11:01 | 116.3 |  | 2001 | 2026 |  |
| espn_cfb_teams | cfbfastR-cfb-data | unwatched | 78 | 2026-08-27T11:09 | 116.3 |  | 2001 | 2026 |  |
| nfl_4th_down_models | nfl-data | unwatched | 6 | 2026-09-02T18:28 | 110.0 |  |  |  |  |
| phf_pbp |  | unwatched | 7 | 2026-09-02T18:29 | 110.0 |  | 2016 | 2023 |  |
| phf_player_boxscores |  | unwatched | 10 | 2026-09-02T18:29 | 110.0 |  | 2016 | 2023 |  |
| phf_schedules |  | unwatched | 10 | 2026-09-02T18:29 | 110.0 |  | 2016 | 2023 |  |
| phf_team_boxscores |  | unwatched | 10 | 2026-09-02T18:29 | 110.0 |  | 2016 | 2023 |  |
| pwhl_shootout | fastRhockey-pwhl-data | stale | 7 | 2026-10-08T13:30 | 74.2 | 10 | 2026 | 2026 | **no** |
| espn_nba_draft | hoopR-nba-data | unwatched | 80 | 2026-10-11T11:57 | 71.3 |  | 2003 | 2027 |  |
| wnba_stats_coaches | wehoop-wnba-stats-data | idle | 92 | 2026-10-11T13:12 | 71.3 | 7 | 1997 | 2026 | yes |
| wnba_stats_draft | wehoop-wnba-stats-data | idle | 95 | 2026-10-11T13:12 | 71.3 | 7 | 1997 | 2026 | yes |
| wnba_stats_standings | wehoop-wnba-stats-data | idle | 8 | 2026-10-11T13:14 | 71.3 | 7 | 2026 | 2026 | yes |
| mlb_parks | sdv-reference-data | unwatched | 2 | 2026-10-11T15:00 | 71.2 |  |  |  |  |
| nfl_ngs_teams | nfl-ngs-data | unwatched | 33 | 2026-10-12T06:52 | 70.5 |  | 2013 | 2026 |  |
| nba_stats_draft_combine | hoopR-nba-stats-data | unwatched | 137 | 2026-10-18T14:16 | 64.2 |  | 2001 | 2027 |  |
| wnba_stats_game_rosters | wehoop-wnba-stats-data | idle | 95 | 2026-10-27T13:13 | 55.3 | 7 | 1997 | 2026 | yes |
| ncaa_mfb_teams | ncaa-mfb-football-data | unwatched | 46 | 2026-10-27T17:13 | 55.1 |  | 2013 | 2026 |  |
| ncaa_mfb_rosters | ncaa-mfb-football-data | stale | 46 | 2026-10-27T17:13 | 55.1 | 12 | 2013 | 2026 | yes |
| mlb_pbp | baseballr-data | idle | 121 | 2026-10-29T12:33 | 53.3 | 7 | 1988 | 2026 | yes |
| mlb_pitches | baseballr-data | idle | 121 | 2026-10-29T12:34 | 53.3 | 7 | 1988 | 2026 | yes |
| mlb_runners | baseballr-data | idle | 121 | 2026-10-29T12:35 | 53.3 | 7 | 1988 | 2026 | yes |
| mlb_schedules | baseballr-data | idle | 121 | 2026-10-29T12:35 | 53.3 | 7 | 1988 | 2026 | yes |
| wnba_stats_lineups | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:13 | 51.3 | 7 | 2026 | 2026 | yes |
| wnba_stats_metric_curves | wehoop-wnba-stats-data | idle | 93 | 2026-10-31T13:13 | 51.3 | 7 | 1997 | 2026 | yes |
| wnba_stats_officials | wehoop-wnba-stats-data | idle | 74 | 2026-10-31T13:13 | 51.3 | 7 | 2004 | 2026 | yes |
| wnba_stats_player_boxscores | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:14 | 51.3 | 7 | 2026 | 2026 | yes |
| wnba_stats_player_season_stats | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:14 | 51.3 | 7 | 2026 | 2026 | yes |
| wnba_stats_rolling_windows | wehoop-wnba-stats-data | idle | 93 | 2026-10-31T13:14 | 51.3 | 7 | 1997 | 2026 | yes |
| wnba_stats_rosters | wehoop-wnba-stats-data | idle | 95 | 2026-10-31T13:15 | 51.3 | 7 | 1997 | 2026 | yes |
| wnba_stats_shots | wehoop-wnba-stats-data | idle | 95 | 2026-10-31T13:15 | 51.3 | 7 | 1997 | 2026 | yes |
| wnba_stats_team_boxscores | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:15 | 51.3 | 7 | 2026 | 2026 | yes |
| wnba_stats_team_season_stats | wehoop-wnba-stats-data | idle | 8 | 2026-10-31T13:16 | 51.3 | 7 | 2026 | 2026 | yes |
| wnba_stats_leaguedash | wehoop-wnba-stats-data | idle | 771 | 2026-10-31T14:06 | 51.2 | 7 | 1997 | 2026 | yes |
| ncaa_mhockey_groups |  | unwatched | 66 | 2026-11-03T00:16 | 48.8 |  | 1999 | 2027 |  |
| ncaa_whockey_groups |  | unwatched | 66 | 2026-11-03T00:16 | 48.8 |  | 1999 | 2027 |  |
| mlb_groups | sdv-reference-data | unwatched | 263 | 2026-11-03T11:20 | 48.3 |  | 1950 | 2026 |  |
| wnba_groups | sdv-reference-data | unwatched | 75 | 2026-11-03T11:38 | 48.3 |  | 1997 | 2026 |  |
| nba_stats_draft | hoopR-nba-stats-data | unwatched | 95 | 2026-11-08T14:06 | 43.2 |  | 1997 | 2027 |  |
| mlb_statcast | baseballr-data | idle | 40 | 2026-11-09T13:37 | 42.2 | 7 | 2015 | 2026 | yes |
| espn_wnba_schedules | wehoop-wnba-data | idle | 100 | 2026-11-13T10:18 | 38.4 | 7 | 1997 | 2026 | yes |
| espn_wnba_standings | wehoop-wnba-data | idle | 80 | 2026-11-13T10:19 | 38.4 | 7 | 2002 | 2026 | yes |
| espn_wnba_game_rosters | wehoop-wnba-data | idle | 80 | 2026-11-13T10:19 | 38.4 | 7 | 2002 | 2026 | yes |
| espn_wnba_draft | wehoop-wnba-data | idle | 32 | 2026-11-13T11:16 | 38.3 | 7 | 2018 | 2026 | yes |
| espn_wnba_team_season_stats | wehoop-wnba-data | idle | 95 | 2026-11-13T12:56 | 38.3 | 7 | 1997 | 2026 | yes |
| espn_wnba_player_core | wehoop-wnba-data | idle | 79 | 2026-11-13T13:16 | 38.3 | 7 | 2002 | 2026 | yes |
| wnba_stats_matchups | wehoop-wnba-stats-data | idle | 45 | 2026-11-21T06:29 | 30.5 | 7 | 2023 | 2026 | yes |
| espn_wnba_officials | wehoop-wnba-data | idle | 77 | 2026-11-22T15:03 | 29.2 | 7 | 2003 | 2026 | yes |
| ncaa_baseball_crosswalk | baseballr-data | idle | 5 | 2026-11-25T19:57 | 26.0 | 7 |  |  |  |
| ncaa_softball_crosswalk |  | unwatched | 5 | 2026-11-25T19:57 | 26.0 |  |  |  |  |
| ncaa_baseball_groups | sdv-reference-data | unwatched | 42 | 2026-11-25T19:57 | 26.0 |  | 2010 | 2026 |  |
| ncaa_softball_groups | sdv-reference-data | unwatched | 98 | 2026-11-25T19:57 | 26.0 |  | 1982 | 2026 |  |
| soccer_transfermarkt |  | unwatched | 11 | 2026-11-27T05:07 | 24.6 |  |  |  |  |
| cfb_groups | sdv-reference-data | unwatched | 329 | 2026-11-30T14:37 | 21.2 |  | 1950 | 2026 |  |
| mbb_groups | sdv-reference-data | unwatched | 67 | 2026-11-30T14:37 | 21.2 |  | 2002 | 2027 |  |
| nba_groups | sdv-reference-data | unwatched | 129 | 2026-11-30T14:37 | 21.2 |  | 1971 | 2027 |  |
| nfl_groups | sdv-reference-data | unwatched | 129 | 2026-11-30T14:37 | 21.2 |  | 1970 | 2026 |  |
| nhl_groups | sdv-reference-data | unwatched | 229 | 2026-11-30T14:37 | 21.2 |  | 1950 | 2027 |  |
| wbb_groups | sdv-reference-data | unwatched | 67 | 2026-11-30T14:37 | 21.2 |  | 2002 | 2027 |  |
| espn_wnba_player_season_stats | wehoop-wnba-data | idle | 95 | 2026-11-30T19:55 | 21.0 | 7 | 1997 | 2026 | yes |
| cfb_recruits | cfbfastR-cfb-data | stale | 27 | 2026-12-02T16:41 | 19.1 | 12 | 2002 | 2026 | yes |
| nfl_model_artifacts | nfl-data | unwatched | 31 | 2026-12-03T07:36 | 18.5 |  |  |  |  |
| nhl_pregame_snapshots | fastRhockey-nhl-data | stale | 5 | 2026-12-03T08:07 | 18.5 | 8 | 2027 | 2027 | yes |
| ncaa_baseball_rosters | baseballr-data | idle | 52 | 2026-12-05T02:12 | 16.7 | 7 | 2011 | 2026 | yes |
| ncaa_baseball_teams | baseballr-data | idle | 52 | 2026-12-05T02:14 | 16.7 | 7 | 2011 | 2026 | yes |
| ncaa_baseball_games | baseballr-data | idle | 49 | 2026-12-05T02:19 | 16.7 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_situational_stats | baseballr-data | idle | 49 | 2026-12-05T02:30 | 16.7 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_player_stats | baseballr-data | idle | 49 | 2026-12-05T02:38 | 16.7 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_team_stats | baseballr-data | idle | 49 | 2026-12-05T02:52 | 16.7 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_linescore | baseballr-data | idle | 49 | 2026-12-05T02:57 | 16.7 | 7 | 2012 | 2026 | yes |
| ncaa_baseball_schedules | baseballr-data | idle | 64 | 2026-12-05T03:00 | 16.7 | 7 | 2011 | 2026 | yes |
| ncaa_baseball_pbp | baseballr-data | idle | 56 | 2026-12-05T03:52 | 16.6 | 7 | 2012 | 2026 | yes |
| espn_cfb_model_artifacts | cfbfastR-cfb-data | unwatched | 1 | 2026-12-05T13:54 | 16.2 |  |  |  |  |
| espn_nba_pbp_pre_order_2026-12 | hoopR-nba-data | snapshot | 82 | 2026-12-05T15:29 | 16.2 |  | 2002 | 2027 |  |
| espn_wnba_pbp_pre_order_2026-12 | wehoop-wnba-data | snapshot | 79 | 2026-12-05T15:45 | 16.1 |  | 2002 | 2026 |  |
| espn_mens_college_basketball_pbp_pre_order_2026-12 | hoopR-mbb-data | snapshot | 73 | 2026-12-05T18:44 | 16.0 |  | 2003 | 2027 |  |
| espn_womens_college_basketball_pbp_pre_order_2026-12 | wehoop-wbb-data | snapshot | 76 | 2026-12-05T20:46 | 15.9 |  | 2004 | 2027 |  |
| nba_stats_pbp_pre_order_2026-12 | hoopR-nba-stats-data | snapshot | 94 | 2026-12-05T21:11 | 15.9 |  | 1997 | 2027 |  |
| wnba_stats_pbp_pre_order_2026-12 | wehoop-wnba-stats-data | snapshot | 99 | 2026-12-05T21:21 | 15.9 |  | 1997 | 2026 |  |
| nba_stats_possessions_pre_order_2026-12 | hoopR-nba-stats-data | snapshot | 94 | 2026-12-05T21:34 | 15.9 |  | 1997 | 2027 |  |
| wnba_stats_possessions_pre_order_2026-12 | wehoop-wnba-stats-data | snapshot | 91 | 2026-12-05T21:38 | 15.9 |  | 1997 | 2026 |  |
| nba_stats_lineups_pre_order_2026-12 | hoopR-nba-stats-data | snapshot | 64 | 2026-12-05T21:47 | 15.9 |  | 2008 | 2027 |  |
| wnba_stats_lineups_pre_order_2026-12 | wehoop-wnba-stats-data | snapshot | 8 | 2026-12-05T21:47 | 15.9 |  | 2026 | 2026 |  |
| nba_stats_game_lineups_pre_order_2026-12 | hoopR-nba-stats-data | snapshot | 94 | 2026-12-05T21:53 | 15.9 |  | 1997 | 2027 |  |
| wnba_stats_game_lineups_pre_order_2026-12 | wehoop-wnba-stats-data | snapshot | 91 | 2026-12-05T21:56 | 15.9 |  | 1997 | 2026 |  |
| wnba_crosswalk | wehoop-wnba-data | idle | 232 | 2026-12-06T17:23 | 15.1 | 7 | 2002 | 2026 | yes |
| cfb_poll_analytics | cfbfastR-cfb-data | stale | 73 | 2026-12-06T21:35 | 14.9 | 12 | 2004 | 2026 | yes |
| cfb_poll_week_summary | cfbfastR-cfb-data | stale | 73 | 2026-12-06T21:36 | 14.9 | 12 | 2004 | 2026 | yes |
| wnba_stats_gravity | wehoop-wnba-stats-data | idle | 9 | 2026-12-07T18:49 | 14.0 | 7 | 2025 | 2026 | yes |
| wnba_stats_shot_quality | wehoop-wnba-stats-data | idle | 9 | 2026-12-07T18:49 | 14.0 | 7 | 2025 | 2026 | yes |
| cfb_fpi_weekly | cfbfastR-cfb-data | stale | 70 | 2026-12-08T03:16 | 13.7 | 12 | 2005 | 2026 | yes |
| venues |  | unwatched | 2 | 2026-12-11T06:21 | 10.5 |  |  |  |  |
| ncaa_mbb_team_ids | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-11T12:30 | 10.3 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_team_rosters | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-11T12:32 | 10.3 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_team_ids | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-11T12:50 | 10.3 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_team_rosters | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-11T12:51 | 10.3 | 14 | 2010 | 2027 | yes |
| nhl_xg_models |  | unwatched | 12 | 2026-12-11T15:12 | 10.2 |  |  |  |  |
| wnba_stats_game_lineups | wehoop-wnba-stats-data | idle | 91 | 2026-12-11T16:13 | 10.1 | 7 | 1997 | 2026 | yes |
| wnba_stats_pbp | wehoop-wnba-stats-data | idle | 96 | 2026-12-11T16:13 | 10.1 | 7 | 1997 | 2026 | yes |
| wnba_stats_possessions | wehoop-wnba-stats-data | idle | 91 | 2026-12-11T16:13 | 10.1 | 7 | 1997 | 2026 | yes |
| espn_wnba_team_boxscores | wehoop-wnba-data | idle | 76 | 2026-12-11T17:47 | 10.1 | 7 | 2003 | 2026 | yes |
| espn_wnba_player_boxscores | wehoop-wnba-data | idle | 79 | 2026-12-11T17:48 | 10.1 | 7 | 2002 | 2026 | yes |
| espn_wnba_pbp | wehoop-wnba-data | idle | 79 | 2026-12-12T00:04 | 9.8 | 7 | 2002 | 2026 | yes |
| espn_wnba_shots | wehoop-wnba-data | idle | 80 | 2026-12-12T00:04 | 9.8 | 7 | 2002 | 2026 | yes |
| mlb_hitting_models | baseballr-data | idle | 182 | 2026-12-12T02:46 | 9.7 | 7 | 2015 | 2026 | yes |
| mlb_pitching_models | baseballr-data | idle | 221 | 2026-12-12T02:51 | 9.7 | 7 | 2015 | 2026 | yes |
| mlb_game_state | baseballr-data | idle | 149 | 2026-12-12T05:39 | 9.6 | 7 | 2015 | 2026 | yes |
| wnba_stats_player_game_logs | wehoop-wnba-stats-data | idle | 95 | 2026-12-13T03:25 | 8.7 | 7 | 1997 | 2026 | yes |
| wnba_stats_schedules | wehoop-wnba-stats-data | idle | 105 | 2026-12-13T03:25 | 8.7 | 7 | 1997 | 2026 | yes |
| wnba_current_impact | wehoop-wnba-stats-data | idle | 62 | 2026-12-13T10:06 | 8.4 | 7 | 2007 | 2026 | yes |
| wnba_player_impact | wehoop-wnba-stats-data | idle | 186 | 2026-12-13T10:29 | 8.4 | 7 | 1997 | 2026 | yes |
| wnba_shot_value | wehoop-wnba-stats-data | idle | 183 | 2026-12-13T22:11 | 7.9 | 7 | 1997 | 2026 | yes |
| wnba_playtype_impact | wehoop-wnba-stats-data | idle | 15 | 2026-12-13T22:11 | 7.9 | 7 | 2023 | 2026 | yes |
| nba_current_impact | hoopR-nba-stats-data | fresh | 65 | 2026-12-14T02:07 | 7.7 | 8 | 2007 | 2027 | yes |
| ncaa_mbb_rapm | ncaa-mbb-hoops-data | fresh | 55 | 2026-12-14T21:15 | 6.9 | 14 | 2011 | 2027 | yes |
| cfb_player_war | cfbfastR-cfb-data | fresh | 77 | 2026-12-15T02:43 | 6.7 | 12 | 2004 | 2026 | yes |
| nfl_player_war | nfl-data | fresh | 68 | 2026-12-15T15:04 | 6.2 | 10 | 2006 | 2026 | yes |
| cfb_model_artifacts | cfbfastR-cfb-data | unwatched | 38 | 2026-12-15T16:15 | 6.1 |  |  |  |  |
| mlb_savant_swing_path | baseballr-data | idle | 16 | 2026-12-16T02:40 | 5.7 | 7 | 2023 | 2026 | yes |
| mlb_savant_active_spin | baseballr-data | idle | 34 | 2026-12-16T02:47 | 5.7 | 7 | 2017 | 2026 | yes |
| mlb_savant_arm_angles | baseballr-data | idle | 25 | 2026-12-16T02:50 | 5.7 | 7 | 2020 | 2026 | yes |
| mlb_savant_arm_strength | baseballr-data | idle | 25 | 2026-12-16T02:51 | 5.7 | 7 | 2020 | 2026 | yes |
| mlb_savant_baserunning | baseballr-data | idle | 37 | 2026-12-16T02:54 | 5.7 | 7 | 2016 | 2026 | yes |
| mlb_savant_baserunning_run_value | baseballr-data | idle | 37 | 2026-12-16T02:56 | 5.7 | 7 | 2016 | 2026 | yes |
| mlb_savant_basestealing_run_value | baseballr-data | idle | 37 | 2026-12-16T02:59 | 5.7 | 7 | 2016 | 2026 | yes |
| mlb_savant_bat_tracking | baseballr-data | idle | 16 | 2026-12-16T03:02 | 5.7 | 7 | 2023 | 2026 | yes |
| mlb_savant_batted_ball | baseballr-data | idle | 40 | 2026-12-16T03:09 | 5.7 | 7 | 2015 | 2026 | yes |
| mlb_savant_catch_probability | baseballr-data | idle | 37 | 2026-12-16T03:12 | 5.7 | 7 | 2016 | 2026 | yes |
| mlb_savant_catcher_blocking | baseballr-data | idle | 31 | 2026-12-16T03:14 | 5.7 | 7 | 2018 | 2026 | yes |
| mlb_savant_catcher_framing | baseballr-data | idle | 31 | 2026-12-16T03:16 | 5.7 | 7 | 2018 | 2026 | yes |
| mlb_savant_catcher_stance | baseballr-data | idle | 25 | 2026-12-16T03:19 | 5.7 | 7 | 2020 | 2026 | yes |
| mlb_savant_catcher_throwing | baseballr-data | idle | 37 | 2026-12-16T03:47 | 5.6 | 7 | 2016 | 2026 | yes |
| mlb_savant_exit_velocity_barrels | baseballr-data | idle | 40 | 2026-12-16T03:49 | 5.6 | 7 | 2015 | 2026 | yes |
| mlb_savant_expected_stats | baseballr-data | idle | 40 | 2026-12-16T03:51 | 5.6 | 7 | 2015 | 2026 | yes |
| mlb_savant_fielding_run_value | baseballr-data | idle | 37 | 2026-12-16T03:53 | 5.6 | 7 | 2016 | 2026 | yes |
| mlb_savant_home_runs | baseballr-data | idle | 28 | 2026-12-16T03:54 | 5.6 | 7 | 2019 | 2026 | yes |
| mlb_savant_outfield_directional_oaa | baseballr-data | idle | 37 | 2026-12-16T03:56 | 5.6 | 7 | 2016 | 2026 | yes |
| mlb_savant_outfield_jump | baseballr-data | idle | 37 | 2026-12-16T03:57 | 5.6 | 7 | 2016 | 2026 | yes |
| mlb_savant_outs_above_average | baseballr-data | idle | 37 | 2026-12-16T03:58 | 5.6 | 7 | 2016 | 2026 | yes |
| mlb_savant_park_factors | baseballr-data | idle | 40 | 2026-12-16T04:00 | 5.6 | 7 | 2015 | 2026 | yes |
| mlb_savant_percentile_rankings | baseballr-data | idle | 40 | 2026-12-16T04:02 | 5.6 | 7 | 2015 | 2026 | yes |
| mlb_savant_pitch_arsenal_stats | baseballr-data | idle | 28 | 2026-12-16T04:03 | 5.6 | 7 | 2019 | 2026 | yes |
| mlb_savant_pitch_arsenals | baseballr-data | idle | 61 | 2026-12-16T04:07 | 5.6 | 7 | 2008 | 2026 | yes |
| mlb_savant_pitch_movement | baseballr-data | idle | 34 | 2026-12-16T04:09 | 5.6 | 7 | 2017 | 2026 | yes |
| mlb_savant_pitch_tempo | baseballr-data | idle | 55 | 2026-12-16T04:11 | 5.6 | 7 | 2010 | 2026 | yes |
| mlb_savant_pitcher_running_game | baseballr-data | idle | 37 | 2026-12-16T04:13 | 5.6 | 7 | 2016 | 2026 | yes |
| mlb_savant_poptime | baseballr-data | idle | 40 | 2026-12-16T04:15 | 5.6 | 7 | 2015 | 2026 | yes |
| mlb_savant_running_splits | baseballr-data | idle | 40 | 2026-12-16T04:17 | 5.6 | 7 | 2015 | 2026 | yes |
| mlb_savant_spin_direction | baseballr-data | idle | 25 | 2026-12-16T04:18 | 5.6 | 7 | 2020 | 2026 | yes |
| mlb_savant_sprint_speed | baseballr-data | idle | 40 | 2026-12-16T04:20 | 5.6 | 7 | 2015 | 2026 | yes |
| mlb_savant_swing_take | baseballr-data | idle | 61 | 2026-12-16T04:48 | 5.6 | 7 | 2008 | 2026 | yes |
| mlb_savant_swing_timing | baseballr-data | idle | 16 | 2026-12-16T04:49 | 5.6 | 7 | 2023 | 2026 | yes |
| mlb_savant_timer_infractions | baseballr-data | idle | 16 | 2026-12-16T04:50 | 5.6 | 7 | 2023 | 2026 | yes |
| mlb_savant_year_to_year | baseballr-data | idle | 31 | 2026-12-16T04:52 | 5.6 | 7 | 2017 | 2025 | **no** |
| nfl_ratings_weekly | nfl-data | fresh | 32 | 2026-12-16T06:51 | 5.5 | 10 | 1999 | 2026 | yes |
| wnba_stats_team_strength | wehoop-wnba-stats-data | idle | 93 | 2026-12-16T15:42 | 5.2 | 7 | 1997 | 2026 | yes |
| espn_wbb_event_odds |  | unwatched | 3 | 2026-12-16T16:38 | 5.1 |  | 2027 | 2027 |  |
| nba_stats_game_matchups | hoopR-nba-stats-data | fresh | 34 | 2026-12-18T13:40 | 3.2 | 8 | 2018 | 2027 | yes |
| mlb_fielding_models | baseballr-data | idle | 293 | 2026-12-18T21:55 | 2.9 | 7 | 2015 | 2026 | yes |
| espn_cfb_adv_st_blocks | cfbfastR-cfb-data | fresh | 61 | 2026-12-19T21:57 | 1.9 | 12 | 2008 | 2026 | yes |
| espn_cfb_usage_st_blocks | cfbfastR-cfb-data | fresh | 61 | 2026-12-19T22:02 | 1.9 | 12 | 2008 | 2026 | yes |
| nhl_shootout | fastRhockey-nhl-data | fresh | 58 | 2026-12-20T08:07 | 1.5 | 8 | 2010 | 2027 | yes |
| espn_cfb_rosters | cfbfastR-cfb-data | fresh | 76 | 2026-12-20T09:20 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_pbp | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:27 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_team_box | cfbfastR-cfb-data | fresh | 95 | 2026-12-20T09:28 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_drives | cfbfastR-cfb-data | fresh | 95 | 2026-12-20T09:28 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_player_box | cfbfastR-cfb-data | fresh | 95 | 2026-12-20T09:29 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_play_participants | cfbfastR-cfb-data | fresh | 55 | 2026-12-20T09:29 | 1.4 | 12 | 2014 | 2026 | yes |
| espn_cfb_betting | cfbfastR-cfb-data | fresh | 95 | 2026-12-20T09:29 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_schedules | cfbfastR-cfb-data | fresh | 95 | 2026-12-20T09:29 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_power_index | cfbfastR-cfb-data | fresh | 81 | 2026-12-20T09:30 | 1.4 | 12 | 2005 | 2026 | yes |
| espn_cfb_linescores | cfbfastR-cfb-data | fresh | 95 | 2026-12-20T09:30 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_game_rosters | cfbfastR-cfb-data | fresh | 95 | 2026-12-20T09:30 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_team | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:31 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_passing | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:31 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_rushing | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:31 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_receiving | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:32 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_defensive | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:32 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_turnover | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:32 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_drives | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:32 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_situational | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:32 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_team_gamelog | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:33 | 1.4 | 12 | 2004 | 2026 | yes |
| cfb_team_opponent_splits | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:33 | 1.4 | 12 | 2004 | 2026 | yes |
| cfb_metric_curves | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:33 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_defensive_players | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:33 | 1.4 | 12 | 2004 | 2026 | yes |
| cfb_schedules | cfbfastR-cfb-data | fresh | 80 | 2026-12-20T09:33 | 1.4 | 12 | 2001 | 2026 | yes |
| espn_cfb_adv_specialists | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:33 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_team_tendencies | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:35 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_coach_tendencies | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:37 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_percentiles | cfbfastR-cfb-data | fresh | 85 | 2026-12-20T09:37 | 1.4 | 12 | 2004 | 2026 | yes |
| cfb_rolling_windows | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:38 | 1.4 | 12 | 2004 | 2026 | yes |
| cfb_defense_vs_position | cfbfastR-cfb-data | fresh | 43 | 2026-12-20T09:40 | 1.4 | 12 | 2014 | 2026 | yes |
| espn_cfb_adv_player_usage | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:44 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_model_pbp | cfbfastR-cfb-data | fresh | 177 | 2026-12-20T09:45 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_position_group_usage | cfbfastR-cfb-data | fresh | 43 | 2026-12-20T09:45 | 1.4 | 12 | 2014 | 2026 | yes |
| cfb_team_portal | cfbfastR-cfb-data | fresh | 14 | 2026-12-20T09:45 | 1.4 | 12 | 2015 | 2026 | yes |
| espn_cfb_adv_tackles | cfbfastR-cfb-data | fresh | 43 | 2026-12-20T09:46 | 1.4 | 12 | 2014 | 2026 | yes |
| espn_cfb_adv_position_group_tackles | cfbfastR-cfb-data | fresh | 43 | 2026-12-20T09:47 | 1.4 | 12 | 2014 | 2026 | yes |
| espn_cfb_adv_team_usage | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:48 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_drive_scripting | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:49 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_players | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:50 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_position_groups | cfbfastR-cfb-data | fresh | 43 | 2026-12-20T09:51 | 1.4 | 12 | 2014 | 2026 | yes |
| espn_cfb_usage_tackles | cfbfastR-cfb-data | fresh | 43 | 2026-12-20T09:52 | 1.4 | 12 | 2014 | 2026 | yes |
| espn_cfb_usage_position_group_tackles | cfbfastR-cfb-data | fresh | 43 | 2026-12-20T09:52 | 1.4 | 12 | 2014 | 2026 | yes |
| espn_cfb_usage_teams | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:53 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_drive_scripting | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:54 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_st_kickers | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:55 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_st_punters | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:56 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_st_returners | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:57 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_adv_st_team | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:59 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_st_kickers | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T09:59 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_st_punters | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T10:00 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_st_returners | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T10:01 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_usage_st_team | cfbfastR-cfb-data | fresh | 73 | 2026-12-20T10:03 | 1.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_coach_careers | cfbfastR-cfb-data | fresh | 7 | 2026-12-20T10:04 | 1.4 | 12 |  |  |  |
| espn_wnba_rosters | wehoop-wnba-data | idle | 14 | 2026-12-20T11:41 | 1.3 | 7 | 2024 | 2026 | yes |
| ncaa_mfb_schedule | ncaa-mfb-football-data | fresh | 46 | 2026-12-20T15:58 | 1.1 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_pbp | ncaa-mfb-football-data | fresh | 46 | 2026-12-20T15:58 | 1.1 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_pbp_cfbfastr | ncaa-mfb-football-data | fresh | 46 | 2026-12-20T15:59 | 1.1 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_team_stats | ncaa-mfb-football-data | fresh | 46 | 2026-12-20T15:59 | 1.1 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_player_stats | ncaa-mfb-football-data | fresh | 46 | 2026-12-20T15:59 | 1.1 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_drives | ncaa-mfb-football-data | fresh | 46 | 2026-12-20T15:59 | 1.1 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_officials | ncaa-mfb-football-data | fresh | 46 | 2026-12-20T15:59 | 1.1 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_linescore | ncaa-mfb-football-data | fresh | 46 | 2026-12-20T16:00 | 1.1 | 12 | 2013 | 2026 | yes |
| ncaa_mfb_qa | ncaa-mfb-football-data | fresh | 60 | 2026-12-20T16:00 | 1.1 | 12 | 2013 | 2026 | yes |
| mbb_ratings | hoopR-mbb-data | fresh | 27 | 2026-12-20T17:33 | 1.1 | 7 | 2006 | 2027 | yes |
| mbb_player_value | hoopR-mbb-data | fresh | 28 | 2026-12-20T17:33 | 1.1 | 7 | 2006 | 2027 | yes |
| wbb_ratings | wehoop-wbb-data | fresh | 24 | 2026-12-20T17:34 | 1.1 | 7 | 2009 | 2027 | yes |
| wbb_player_value | wehoop-wbb-data | fresh | 20 | 2026-12-20T17:34 | 1.1 | 7 | 2014 | 2027 | yes |
| pwhl_xg_pbp | fastRhockey-pwhl-data | fresh | 17 | 2026-12-20T18:04 | 1.1 | 10 | 2024 | 2027 | yes |
| nfl_team_summaries | nfl-data | fresh | 30 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_passing | nfl-data | fresh | 30 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_rushing | nfl-data | fresh | 30 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_receiving | nfl-data | fresh | 30 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_percentiles | nfl-data | fresh | 30 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_player_percentiles | nfl-data | fresh | 30 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_league_averages | nfl-data | fresh | 30 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_team_opponent_splits | nfl-data | fresh | 30 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_team_adjustment_ledger | nfl-data | fresh | 89 | 2026-12-20T23:04 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_metric_curves | nfl-data | fresh | 32 | 2026-12-20T23:05 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_defense_vs_position | nfl-data | fresh | 32 | 2026-12-20T23:05 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_adjusted_breakdowns | nfl-data | fresh | 89 | 2026-12-20T23:05 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_special_teams_phase | nfl-data | fresh | 89 | 2026-12-20T23:05 | 0.8 | 10 | 1999 | 2026 | yes |
| nfl_team_week_profile | nfl-data | fresh | 89 | 2026-12-20T23:06 | 0.8 | 10 | 1999 | 2026 | yes |
| espn_nfl_pbp | nfl-data | fresh | 26 | 2026-12-20T23:06 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_qa | nfl-data | fresh | 51 | 2026-12-20T23:06 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_team_box | nfl-data | fresh | 26 | 2026-12-20T23:06 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_player_box | nfl-data | fresh | 26 | 2026-12-20T23:06 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_team | nfl-data | fresh | 26 | 2026-12-20T23:06 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_passing | nfl-data | fresh | 26 | 2026-12-20T23:06 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_rushing | nfl-data | fresh | 26 | 2026-12-20T23:07 | 0.8 | 10 | 2002 | 2026 | yes |
| nfl_model_pbp | nfl-data | fresh | 173 | 2026-12-20T23:07 | 0.8 | 10 | 1999 | 2026 | yes |
| espn_nfl_adv_receiving | nfl-data | fresh | 26 | 2026-12-20T23:07 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_defensive | nfl-data | fresh | 26 | 2026-12-20T23:07 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_turnover | nfl-data | fresh | 26 | 2026-12-20T23:07 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_drives | nfl-data | fresh | 26 | 2026-12-20T23:07 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_situational | nfl-data | fresh | 26 | 2026-12-20T23:07 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_defensive_players | nfl-data | fresh | 26 | 2026-12-20T23:07 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_specialists | nfl-data | fresh | 26 | 2026-12-20T23:07 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_play_participants | nfl-data | fresh | 14 | 2026-12-20T23:07 | 0.8 | 10 | 2014 | 2026 | yes |
| espn_nfl_drives | nfl-data | fresh | 26 | 2026-12-20T23:08 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_player_usage | nfl-data | fresh | 26 | 2026-12-20T23:08 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_position_group_usage | nfl-data | fresh | 14 | 2026-12-20T23:08 | 0.8 | 10 | 2014 | 2026 | yes |
| espn_nfl_adv_tackles | nfl-data | fresh | 14 | 2026-12-20T23:08 | 0.8 | 10 | 2014 | 2026 | yes |
| espn_nfl_adv_position_group_tackles | nfl-data | fresh | 14 | 2026-12-20T23:08 | 0.8 | 10 | 2014 | 2026 | yes |
| espn_nfl_adv_team_usage | nfl-data | fresh | 26 | 2026-12-20T23:08 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_drive_scripting | nfl-data | fresh | 26 | 2026-12-20T23:08 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_st_kickers | nfl-data | fresh | 26 | 2026-12-20T23:08 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_st_punters | nfl-data | fresh | 26 | 2026-12-20T23:08 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_st_returners | nfl-data | fresh | 26 | 2026-12-20T23:09 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_adv_st_blocks | nfl-data | fresh | 23 | 2026-12-20T23:09 | 0.8 | 10 | 2005 | 2026 | yes |
| espn_nfl_adv_st_team | nfl-data | fresh | 26 | 2026-12-20T23:09 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_players | nfl-data | fresh | 26 | 2026-12-20T23:09 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_position_groups | nfl-data | fresh | 14 | 2026-12-20T23:09 | 0.8 | 10 | 2014 | 2026 | yes |
| espn_nfl_usage_tackles | nfl-data | fresh | 14 | 2026-12-20T23:09 | 0.8 | 10 | 2014 | 2026 | yes |
| espn_nfl_usage_position_group_tackles | nfl-data | fresh | 14 | 2026-12-20T23:09 | 0.8 | 10 | 2014 | 2026 | yes |
| espn_nfl_usage_teams | nfl-data | fresh | 26 | 2026-12-20T23:09 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_drive_scripting | nfl-data | fresh | 26 | 2026-12-20T23:09 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_st_kickers | nfl-data | fresh | 26 | 2026-12-20T23:10 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_st_punters | nfl-data | fresh | 26 | 2026-12-20T23:10 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_st_returners | nfl-data | fresh | 26 | 2026-12-20T23:10 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_usage_st_blocks | nfl-data | fresh | 23 | 2026-12-20T23:10 | 0.8 | 10 | 2005 | 2026 | yes |
| espn_nfl_usage_st_team | nfl-data | fresh | 26 | 2026-12-20T23:10 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_team_tendencies | nfl-data | fresh | 26 | 2026-12-20T23:10 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_coach_tendencies | nfl-data | fresh | 26 | 2026-12-20T23:10 | 0.8 | 10 | 2002 | 2026 | yes |
| nfl_rolling_windows | nfl-data | fresh | 26 | 2026-12-20T23:10 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_nfl_coach_careers | nfl-data | fresh | 1 | 2026-12-20T23:11 | 0.8 | 10 |  |  |  |
| nfl_paper_index_games | nfl-data | fresh | 29 | 2026-12-20T23:11 | 0.8 | 10 | 2002 | 2026 | yes |
| espn_cfb_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:46 | 0.6 |  | 2026 | 2026 |  |
| espn_mlb_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:46 | 0.6 |  | 2026 | 2026 |  |
| espn_nba_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:46 | 0.6 |  | 2027 | 2027 |  |
| espn_nfl_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:46 | 0.6 |  | 2026 | 2026 |  |
| espn_nhl_injuries | cfbfastR-cfb-data | unwatched | 4 | 2026-12-21T05:46 | 0.6 |  | 2026 | 2027 |  |
| espn_wnba_injuries | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:47 | 0.6 |  | 2026 | 2026 |  |
| espn_mlb_depthcharts | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:50 | 0.6 |  | 2026 | 2026 |  |
| espn_nba_depthcharts | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:50 | 0.6 |  | 2027 | 2027 |  |
| espn_nfl_depthcharts | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:50 | 0.6 |  | 2026 | 2026 |  |
| espn_nhl_depthcharts | cfbfastR-cfb-data | unwatched | 3 | 2026-12-21T05:50 | 0.6 |  | 2027 | 2027 |  |
| espn_mlb_transactions |  | unwatched | 3 | 2026-12-21T05:50 | 0.6 |  | 2026 | 2026 |  |
| espn_nba_transactions | hoopR-nba-data | fresh | 3 | 2026-12-21T05:50 | 0.6 | 8 | 2027 | 2027 | yes |
| espn_nfl_transactions | nfl-data | fresh | 3 | 2026-12-21T05:50 | 0.6 | 10 | 2026 | 2026 | yes |
| espn_nhl_transactions |  | unwatched | 3 | 2026-12-21T05:51 | 0.6 |  | 2027 | 2027 |  |
| espn_wnba_transactions | wehoop-wnba-data | idle | 3 | 2026-12-21T05:51 | 0.6 | 7 | 2026 | 2026 | yes |
| espn_cfb_coaches | cfbfastR-cfb-data | fresh | 3 | 2026-12-21T06:10 | 0.5 | 12 | 2026 | 2026 | yes |
| espn_mbb_coaches |  | unwatched | 3 | 2026-12-21T06:10 | 0.5 |  | 2027 | 2027 |  |
| espn_mlb_coaches |  | unwatched | 3 | 2026-12-21T06:10 | 0.5 |  | 2026 | 2026 |  |
| espn_nba_coaches | hoopR-nba-data | fresh | 3 | 2026-12-21T06:10 | 0.5 | 8 | 2027 | 2027 | yes |
| espn_nfl_coaches | nfl-data | fresh | 3 | 2026-12-21T06:10 | 0.5 | 10 | 2026 | 2026 | yes |
| espn_nhl_coaches |  | unwatched | 3 | 2026-12-21T06:10 | 0.5 |  | 2027 | 2027 |  |
| espn_wbb_coaches |  | unwatched | 3 | 2026-12-21T06:10 | 0.5 |  | 2027 | 2027 |  |
| espn_wnba_coaches | wehoop-wnba-data | idle | 3 | 2026-12-21T06:10 | 0.5 | 7 | 2026 | 2026 | yes |
| espn_cfb_futures | cfbfastR-cfb-data | fresh | 3 | 2026-12-21T06:11 | 0.5 | 12 | 2026 | 2026 | yes |
| espn_mbb_futures |  | unwatched | 3 | 2026-12-21T06:11 | 0.5 |  | 2027 | 2027 |  |
| espn_mlb_futures |  | unwatched | 3 | 2026-12-21T06:11 | 0.5 |  | 2026 | 2026 |  |
| espn_nba_futures | hoopR-nba-data | fresh | 3 | 2026-12-21T06:11 | 0.5 | 8 | 2027 | 2027 | yes |
| espn_nfl_futures | nfl-data | fresh | 3 | 2026-12-21T06:11 | 0.5 | 10 | 2026 | 2026 | yes |
| espn_nhl_futures |  | unwatched | 3 | 2026-12-21T06:11 | 0.5 |  | 2027 | 2027 |  |
| espn_wnba_futures | wehoop-wnba-data | idle | 3 | 2026-12-21T06:11 | 0.5 | 7 | 2026 | 2026 | yes |
| espn_cfb_event_odds | cfbfastR-cfb-data | fresh | 3 | 2026-12-21T06:13 | 0.5 | 12 | 2026 | 2026 | yes |
| espn_mbb_event_odds |  | unwatched | 3 | 2026-12-21T06:13 | 0.5 |  | 2027 | 2027 |  |
| espn_nba_event_odds | hoopR-nba-data | fresh | 3 | 2026-12-21T06:13 | 0.5 | 8 | 2027 | 2027 | yes |
| espn_nfl_event_odds | nfl-data | fresh | 3 | 2026-12-21T06:13 | 0.5 | 10 | 2026 | 2026 | yes |
| espn_nhl_event_odds |  | unwatched | 3 | 2026-12-21T06:13 | 0.5 |  | 2027 | 2027 |  |
| yahoo_nfl_injuries |  | unwatched | 3 | 2026-12-21T06:14 | 0.5 |  | 2026 | 2026 |  |
| yahoo_nba_odds |  | unwatched | 3 | 2026-12-21T06:14 | 0.5 |  | 2027 | 2027 |  |
| yahoo_nfl_odds |  | unwatched | 3 | 2026-12-21T06:14 | 0.5 |  | 2026 | 2026 |  |
| yahoo_nfl_transactions |  | unwatched | 3 | 2026-12-21T06:15 | 0.5 |  | 2026 | 2026 |  |
| nhl_pbp_full | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:04 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_skater_boxscores | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:04 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_goalie_boxscores | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:05 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_team_boxscores | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:05 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_game_info | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:05 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_game_rosters | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:05 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_shifts | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:06 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_scoring | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:06 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_penalties | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:06 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_scratches | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:06 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_linescore | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:06 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_three_stars | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:07 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_officials | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:07 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_shots_by_period | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:07 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_pbp_lite | fastRhockey-nhl-data | fresh | 109 | 2026-12-21T08:07 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_player_boxscores | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:07 | 0.5 | 8 | 2010 | 2027 | yes |
| nhl_rosters | fastRhockey-nhl-data | fresh | 58 | 2026-12-21T08:08 | 0.5 | 8 | 2010 | 2027 | yes |
| nba_player_impact | hoopR-nba-stats-data | fresh | 192 | 2026-12-21T09:00 | 0.4 | 8 | 1997 | 2027 | yes |
| cfb_crosswalk | cfbfastR-cfb-data | fresh | 59 | 2026-12-21T09:20 | 0.4 | 12 | 2004 | 2026 | yes |
| nhl_schedules | fastRhockey-nhl-data | fresh | 64 | 2026-12-21T09:30 | 0.4 | 8 | 2010 | 2027 | yes |
| cfb_paper_index_games | cfbfastR-cfb-data | fresh | 73 | 2026-12-21T09:33 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_passing | cfbfastR-cfb-data | fresh | 85 | 2026-12-21T09:36 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_team_summaries | cfbfastR-cfb-data | fresh | 85 | 2026-12-21T09:36 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_receiving | cfbfastR-cfb-data | fresh | 85 | 2026-12-21T09:36 | 0.4 | 12 | 2004 | 2026 | yes |
| espn_cfb_rushing | cfbfastR-cfb-data | fresh | 85 | 2026-12-21T09:36 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_league_averages | cfbfastR-cfb-data | fresh | 73 | 2026-12-21T09:36 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_team_adjustment_ledger | cfbfastR-cfb-data | fresh | 73 | 2026-12-21T09:36 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_special_teams_phase | cfbfastR-cfb-data | fresh | 73 | 2026-12-21T09:36 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_adjusted_breakdowns | cfbfastR-cfb-data | fresh | 73 | 2026-12-21T09:37 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_ratings_weekly | cfbfastR-cfb-data | fresh | 73 | 2026-12-21T09:38 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_team_summaries_weekly | cfbfastR-cfb-data | fresh | 73 | 2026-12-21T09:40 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_matchup_features | cfbfastR-cfb-data | fresh | 43 | 2026-12-21T09:44 | 0.4 | 12 | 2014 | 2026 | yes |
| cfb_team_talent | cfbfastR-cfb-data | fresh | 25 | 2026-12-21T09:47 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_returning_production | cfbfastR-cfb-data | fresh | 25 | 2026-12-21T09:48 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_ratings | cfbfastR-cfb-data | fresh | 74 | 2026-12-21T09:48 | 0.4 | 12 | 2004 | 2026 | yes |
| cfb_matchup_line | cfbfastR-cfb-data | fresh | 40 | 2026-12-21T09:50 | 0.4 | 12 | 2015 | 2026 | yes |
| espn_cfb_qa | cfbfastR-cfb-data | fresh | 96 | 2026-12-21T09:52 | 0.4 | 12 | 2004 | 2026 | yes |
| nba_shot_value | hoopR-nba-stats-data | fresh | 189 | 2026-12-21T10:30 | 0.4 | 8 | 1997 | 2027 | yes |
| nba_tracking_value | hoopR-nba-stats-data | fresh | 45 | 2026-12-21T10:30 | 0.4 | 8 | 2014 | 2027 | yes |
| nba_playtype | hoopR-nba-stats-data | fresh | 39 | 2026-12-21T10:31 | 0.4 | 8 | 2016 | 2027 | yes |
| nba_play_context | hoopR-nba-stats-data | fresh | 375 | 2026-12-21T10:32 | 0.4 | 8 | 1997 | 2027 | yes |
| espn_mens_college_basketball_team_boxscores | hoopR-mbb-data | fresh | 79 | 2026-12-21T12:09 | 0.3 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_player_boxscores | hoopR-mbb-data | fresh | 79 | 2026-12-21T12:10 | 0.3 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_player_core | hoopR-mbb-data | fresh | 79 | 2026-12-21T12:27 | 0.3 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_schedules | hoopR-mbb-data | fresh | 88 | 2026-12-21T12:27 | 0.3 | 7 | 2002 | 2027 | yes |
| espn_mens_college_basketball_shots | hoopR-mbb-data | fresh | 74 | 2026-12-21T12:28 | 0.3 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_rosters | hoopR-mbb-data | fresh | 14 | 2026-12-21T12:30 | 0.3 | 7 | 2025 | 2027 | yes |
| ncaa_mbb_schedule | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-21T12:31 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_rosters | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-21T12:33 | 0.3 | 14 | 2010 | 2027 | yes |
| espn_nba_team_boxscores | hoopR-nba-data | fresh | 106 | 2026-12-21T12:35 | 0.3 | 8 | 1994 | 2027 | yes |
| espn_nba_player_boxscores | hoopR-nba-data | fresh | 106 | 2026-12-21T12:35 | 0.3 | 8 | 1994 | 2027 | yes |
| espn_nba_player_core | hoopR-nba-data | fresh | 106 | 2026-12-21T12:36 | 0.3 | 8 | 1994 | 2027 | yes |
| espn_nba_schedules | hoopR-nba-data | fresh | 112 | 2026-12-21T12:36 | 0.3 | 8 | 1994 | 2027 | yes |
| espn_nba_shots | hoopR-nba-data | fresh | 83 | 2026-12-21T12:37 | 0.3 | 8 | 2002 | 2027 | yes |
| espn_nba_rosters | hoopR-nba-data | fresh | 14 | 2026-12-21T12:37 | 0.3 | 8 | 2025 | 2027 | yes |
| espn_nba_player_season_stats | hoopR-nba-data | fresh | 107 | 2026-12-21T12:37 | 0.3 | 8 | 1994 | 2027 | yes |
| espn_nba_team_season_stats | hoopR-nba-data | fresh | 107 | 2026-12-21T12:38 | 0.3 | 8 | 1994 | 2027 | yes |
| espn_nba_standings | hoopR-nba-data | fresh | 83 | 2026-12-21T12:38 | 0.3 | 8 | 2002 | 2027 | yes |
| espn_nba_game_rosters | hoopR-nba-data | fresh | 107 | 2026-12-21T12:38 | 0.3 | 8 | 1994 | 2027 | yes |
| espn_nba_officials | hoopR-nba-data | fresh | 107 | 2026-12-21T12:39 | 0.3 | 8 | 1994 | 2027 | yes |
| ncaa_mbb_pbp | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-21T12:41 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_player_box | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-21T12:43 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_team_box | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-21T12:44 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_mbb_lineups | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-21T12:46 | 0.3 | 14 | 2010 | 2027 | yes |
| espn_mens_college_basketball_player_season_stats | hoopR-mbb-data | fresh | 80 | 2026-12-21T12:47 | 0.3 | 7 | 2003 | 2027 | yes |
| espn_mens_college_basketball_team_season_stats | hoopR-mbb-data | fresh | 80 | 2026-12-21T12:48 | 0.3 | 7 | 2003 | 2027 | yes |
| ncaa_mbb_matchup_stints | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-21T12:48 | 0.3 | 14 | 2010 | 2027 | yes |
| espn_mens_college_basketball_standings | hoopR-mbb-data | fresh | 80 | 2026-12-21T12:49 | 0.3 | 7 | 2003 | 2027 | yes |
| ncaa_mbb_possessions | ncaa-mbb-hoops-data | fresh | 58 | 2026-12-21T12:50 | 0.3 | 14 | 2010 | 2027 | yes |
| nfl_ngs_schedules | nfl-ngs-data | fresh | 41 | 2026-12-21T12:51 | 0.3 | 10 | 2009 | 2026 | yes |
| nfl_ngs_passing | nfl-ngs-data | fresh | 27 | 2026-12-21T12:51 | 0.3 | 10 | 2016 | 2026 | yes |
| nfl_ngs_rushing | nfl-ngs-data | fresh | 27 | 2026-12-21T12:52 | 0.3 | 10 | 2016 | 2026 | yes |
| ncaa_mbb_shots | ncaa-mbb-hoops-data | fresh | 31 | 2026-12-21T12:52 | 0.3 | 14 | 2019 | 2027 | yes |
| nfl_ngs_receiving | nfl-ngs-data | fresh | 27 | 2026-12-21T12:52 | 0.3 | 10 | 2016 | 2026 | yes |
| nfl_ngs_statboard_leaders | nfl-ngs-data | fresh | 27 | 2026-12-21T12:52 | 0.3 | 10 | 2016 | 2026 | yes |
| nfl_ngs_leaders | nfl-ngs-data | fresh | 27 | 2026-12-21T12:53 | 0.3 | 10 | 2016 | 2026 | yes |
| espn_mens_college_basketball_game_rosters | hoopR-mbb-data | fresh | 83 | 2026-12-21T12:53 | 0.3 | 7 | 2002 | 2027 | yes |
| nfl_ngs_gamecenter_passers | nfl-ngs-data | fresh | 41 | 2026-12-21T12:53 | 0.3 | 10 | 2009 | 2026 | yes |
| espn_mens_college_basketball_officials | hoopR-mbb-data | fresh | 77 | 2026-12-21T12:53 | 0.3 | 7 | 2003 | 2027 | yes |
| nfl_ngs_gamecenter_rushers | nfl-ngs-data | fresh | 29 | 2026-12-21T12:53 | 0.3 | 10 | 2015 | 2026 | yes |
| nfl_ngs_gamecenter_receivers | nfl-ngs-data | fresh | 29 | 2026-12-21T12:54 | 0.3 | 10 | 2015 | 2026 | yes |
| ncaa_wbb_schedule | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-21T12:54 | 0.3 | 14 | 2010 | 2027 | yes |
| nfl_ngs_gamecenter_pass_rushers | nfl-ngs-data | fresh | 27 | 2026-12-21T12:54 | 0.3 | 10 | 2016 | 2026 | yes |
| nfl_ngs_gamecenter_leaders | nfl-ngs-data | fresh | 27 | 2026-12-21T12:54 | 0.3 | 10 | 2016 | 2026 | yes |
| nfl_ngs_highlights | nfl-ngs-data | fresh | 23 | 2026-12-21T12:54 | 0.3 | 10 | 2018 | 2026 | yes |
| ncaa_wbb_rosters | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-21T12:56 | 0.3 | 14 | 2010 | 2027 | yes |
| nfl_ngs_highlight_participation | nfl-ngs-data | fresh | 23 | 2026-12-21T12:58 | 0.3 | 10 | 2018 | 2026 | yes |
| nfl_ngs_highlight_events | nfl-ngs-data | fresh | 23 | 2026-12-21T13:01 | 0.3 | 10 | 2018 | 2026 | yes |
| nfl_ngs_highlight_tracking | nfl-ngs-data | fresh | 14 | 2026-12-21T13:02 | 0.3 | 10 | 2018 | 2026 | yes |
| espn_mens_college_basketball_pbp | hoopR-mbb-data | fresh | 73 | 2026-12-21T13:02 | 0.3 | 7 | 2003 | 2027 | yes |
| ncaa_wbb_pbp | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-21T13:04 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_player_box | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-21T13:06 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_team_box | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-21T13:08 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_lineups | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-21T13:09 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_matchup_stints | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-21T13:12 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_possessions | ncaa-wbb-hoops-data | fresh | 58 | 2026-12-21T13:14 | 0.3 | 14 | 2010 | 2027 | yes |
| ncaa_wbb_shots | ncaa-wbb-hoops-data | fresh | 31 | 2026-12-21T13:15 | 0.3 | 14 | 2019 | 2027 | yes |
| nba_stats_schedules | hoopR-nba-stats-data | fresh | 98 | 2026-12-21T15:18 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_pbp | hoopR-nba-stats-data | fresh | 94 | 2026-12-21T15:18 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_possessions | hoopR-nba-stats-data | fresh | 94 | 2026-12-21T15:18 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_game_lineups | hoopR-nba-stats-data | fresh | 94 | 2026-12-21T15:18 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_team_strength | hoopR-nba-stats-data | fresh | 95 | 2026-12-21T15:18 | 0.2 | 8 | 1997 | 2027 | yes |
| nba_stats_leaguedash | hoopR-nba-stats-data | fresh | 871 | 2026-12-21T15:21 | 0.2 | 8 | 1996 | 2027 | yes |
| nba_stats_synergy | hoopR-nba-stats-data | fresh | 830 | 2026-12-21T15:23 | 0.2 | 8 | 2016 | 2027 | yes |
| nba_stats_matchups | hoopR-nba-stats-data | fresh | 78 | 2026-12-21T15:23 | 0.2 | 8 | 2018 | 2027 | yes |
| nba_stats_hustle | hoopR-nba-stats-data | fresh | 94 | 2026-12-21T15:23 | 0.2 | 8 | 2016 | 2027 | yes |
| nba_stats_coaches | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:37 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_dunk_scores | hoopR-nba-stats-data | fresh | 11 | 2026-12-21T16:37 | 0.1 | 8 | 2025 | 2027 | yes |
| nba_stats_game_report_moments | hoopR-nba-stats-data | fresh | 5 | 2026-12-21T16:37 | 0.1 | 8 | 2027 | 2027 | yes |
| nba_stats_game_report_shots | hoopR-nba-stats-data | fresh | 5 | 2026-12-21T16:38 | 0.1 | 8 | 2027 | 2027 | yes |
| nba_stats_game_report_spotlights | hoopR-nba-stats-data | fresh | 5 | 2026-12-21T16:38 | 0.1 | 8 | 2027 | 2027 | yes |
| nba_stats_game_rosters | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:38 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_gravity | hoopR-nba-stats-data | fresh | 8 | 2026-12-21T16:38 | 0.1 | 8 | 2026 | 2027 | yes |
| nba_stats_handle_scores | hoopR-nba-stats-data | fresh | 8 | 2026-12-21T16:38 | 0.1 | 8 | 2026 | 2027 | yes |
| nba_stats_injury_report | hoopR-nba-stats-data | fresh | 29 | 2026-12-21T16:39 | 0.1 | 8 | 2019 | 2027 | yes |
| nba_stats_leverage | hoopR-nba-stats-data | fresh | 8 | 2026-12-21T16:39 | 0.1 | 8 | 2026 | 2027 | yes |
| nba_stats_lineups | hoopR-nba-stats-data | fresh | 64 | 2026-12-21T16:40 | 0.1 | 8 | 2008 | 2027 | yes |
| nba_stats_metric_curves | hoopR-nba-stats-data | fresh | 95 | 2026-12-21T16:40 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_officials | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:40 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_player_boxscores | hoopR-nba-stats-data | fresh | 106 | 2026-12-21T16:41 | 0.1 | 8 | 1994 | 2027 | yes |
| nba_stats_player_game_logs | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:41 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_player_season_stats | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:41 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_rolling_windows | hoopR-nba-stats-data | fresh | 95 | 2026-12-21T16:41 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_rosters | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:42 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_shot_quality | hoopR-nba-stats-data | fresh | 8 | 2026-12-21T16:42 | 0.1 | 8 | 2026 | 2027 | yes |
| nba_stats_shots | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:42 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_standings | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:42 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_team_boxscores | hoopR-nba-stats-data | fresh | 106 | 2026-12-21T16:43 | 0.1 | 8 | 1994 | 2027 | yes |
| nba_stats_team_game_logs | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:43 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_team_season_stats | hoopR-nba-stats-data | fresh | 97 | 2026-12-21T16:43 | 0.1 | 8 | 1997 | 2027 | yes |
| nba_stats_zone_defense | hoopR-nba-stats-data | fresh | 8 | 2026-12-21T16:43 | 0.1 | 8 | 2026 | 2027 | yes |
| cfbfastR_cfb_pbp | cfbfastR-data | fresh | 54 | 2026-12-21T16:46 | 0.1 | 12 | 2014 | 2026 | yes |
| espn_nba_pbp | hoopR-nba-data | fresh | 82 | 2026-12-21T16:49 | 0.1 | 8 | 2002 | 2027 | yes |
| espn_womens_college_basketball_team_boxscores | wehoop-wbb-data | fresh | 76 | 2026-12-21T17:10 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_player_boxscores | wehoop-wbb-data | fresh | 76 | 2026-12-21T17:12 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_player_core | wehoop-wbb-data | fresh | 76 | 2026-12-21T17:13 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_schedules | wehoop-wbb-data | fresh | 91 | 2026-12-21T17:13 | 0.1 | 7 | 2001 | 2027 | yes |
| espn_womens_college_basketball_shots | wehoop-wbb-data | fresh | 77 | 2026-12-21T17:14 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_rosters | wehoop-wbb-data | fresh | 11 | 2026-12-21T17:15 | 0.1 | 7 | 2026 | 2027 | yes |
| espn_womens_college_basketball_player_season_stats | wehoop-wbb-data | fresh | 59 | 2026-12-21T17:16 | 0.1 | 7 | 2010 | 2027 | yes |
| espn_womens_college_basketball_team_season_stats | wehoop-wbb-data | fresh | 58 | 2026-12-21T17:16 | 0.1 | 7 | 2010 | 2027 | yes |
| espn_womens_college_basketball_standings | wehoop-wbb-data | fresh | 86 | 2026-12-21T17:17 | 0.1 | 7 | 2001 | 2027 | yes |
| espn_womens_college_basketball_game_rosters | wehoop-wbb-data | fresh | 77 | 2026-12-21T17:18 | 0.1 | 7 | 2004 | 2027 | yes |
| espn_womens_college_basketball_officials | wehoop-wbb-data | fresh | 47 | 2026-12-21T17:18 | 0.1 | 7 | 2014 | 2027 | yes |
| wbb_crosswalk | wehoop-wbb-data | fresh | 175 | 2026-12-21T17:22 | 0.1 | 7 | 2002 | 2027 | yes |
| espn_womens_college_basketball_pbp | wehoop-wbb-data | fresh | 76 | 2026-12-21T17:27 | 0.1 | 7 | 2004 | 2027 | yes |
| mbb_crosswalk | hoopR-mbb-data | fresh | 223 | 2026-12-21T17:54 | 0.1 | 7 | 2002 | 2027 | yes |
| nba_crosswalk | hoopR-nba-data | fresh | 241 | 2026-12-21T18:05 | 0.1 | 8 | 2002 | 2027 | yes |
| pwhl_pbp | fastRhockey-pwhl-data | fresh | 17 | 2026-12-21T18:22 | 0.0 | 10 | 2024 | 2027 | yes |
| nfl_rosters | nfl-data | fresh | 29 | 2026-12-21T18:22 | 0.0 | 10 | 2002 | 2026 | yes |
| pwhl_shifts | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:22 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_skater_boxscores | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:23 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_goalie_boxscores | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:23 | 0.0 | 10 | 2024 | 2027 | yes |
| nfl_players | nfl-data | fresh | 5 | 2026-12-21T18:23 | 0.0 | 10 |  |  |  |
| pwhl_team_boxscores | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:23 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_game_info | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:23 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_game_rosters | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:24 | 0.0 | 10 | 2024 | 2027 | yes |
| nfl_player_stats | nfl-data | fresh | 5 | 2026-12-21T18:24 | 0.0 | 10 |  |  |  |
| pwhl_scoring_summary | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:24 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_penalty_summary | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:24 | 0.0 | 10 | 2024 | 2027 | yes |
| nfl_team_stats | nfl-data | fresh | 5 | 2026-12-21T18:24 | 0.0 | 10 |  |  |  |
| pwhl_three_stars | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:24 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_officials | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:25 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_shots_by_period | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:25 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_player_boxscores | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:25 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_rosters | fastRhockey-pwhl-data | fresh | 16 | 2026-12-21T18:25 | 0.0 | 10 | 2024 | 2027 | yes |
| pwhl_schedules | fastRhockey-pwhl-data | fresh | 22 | 2026-12-21T18:25 | 0.0 | 10 | 2024 | 2027 | yes |
| nfl_espn_qbr | nfl-data | fresh | 6 | 2026-12-21T18:27 | 0.0 | 10 |  |  |  |

## Producers

One row per repo that publishes to `sportsdataverse-data` (config: `producers.json`). `data updated` and `through season` follow the play-by-play tags; `any tag updated` is the newest asset across all of the producer's tags. `idle` = out of season, never an alarm. The last four columns count tag-level problems (detail under Tag problems); they sit beside `state` and never change it.

| repo | state | in season | data updated | any tag updated | through season | update workflows | stale tags | empty tags | season gaps | harness ERRORs |
|---|---|---|---|---|---|---|---|---|---|---|
| [cfbfastR-cfb-data](https://github.com/sportsdataverse/cfbfastR-cfb-data) | fresh | yes | 2026-12-20 | 2026-12-21 | 2026 | `daily_cfb.yml` success 2026-09-29<br>`cfb_ratings_cron.yml` success 2026-12-11<br>`cfb_fpi_weekly.yml` success 2026-12-20<br>`cfb_recruiting_proj_cron.yml` failure 2026-12-05<br>`cfb_model_pipeline.yml` success 2026-11-04<br>`espn_daily_snapshots.yml` success 2026-12-21 | 5 | 0 | 1 | 16 |
| [cfbfastR-data](https://github.com/sportsdataverse/cfbfastR-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2026 | `daily_cfb.yml` success 2026-12-21 | 0 | 0 | 0 | 0 |
| [ncaa-mfb-football-data](https://github.com/sportsdataverse/ncaa-mfb-football-data) | fresh | yes | 2026-12-20 | 2026-12-20 | 2026 | `daily_ncaa_mfb_data.yml` success 2026-12-20 | 1 | 0 | 0 | 0 |
| [nfl-data](https://github.com/sportsdataverse/nfl-data) | fresh | yes | 2026-12-20 | 2026-12-21 | 2026 | `espn_nfl_cron.yml` success 2026-12-20<br>`nfl_pbp_cron.yml` success 2026-12-20<br>`nfl_ratings_weekly.yml` success 2026-12-16<br>`nfl_rosters_players_cron.yml` success 2026-12-21<br>`nfl_model_pipeline.yml` success 2026-11-04 | 0 | 0 | 0 | 1 |
| [nfl-ngs-data](https://github.com/sportsdataverse/nfl-ngs-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2026 | `daily_ngs.yml` success 2026-12-21 | 0 | 0 | 0 | 0 |
| [hoopR-mbb-data](https://github.com/sportsdataverse/hoopR-mbb-data) | failing | yes | 2026-12-21 | 2026-12-21 | 2027 | `daily_mbb.yml` failure 2026-12-21<br>`mbb_models_cron.yml` success 2026-12-20 | 0 | 0 | 0 | 0 |
| [ncaa-mbb-hoops-data](https://github.com/sportsdataverse/ncaa-mbb-hoops-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2027 | `ncaa_mbb_models.yml` success 2026-11-04 | 1 | 0 | 1 | 0 |
| [hoopR-nba-data](https://github.com/sportsdataverse/hoopR-nba-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2027 | `daily_nba.yml` success 2026-12-21 | 0 | 0 | 0 | 0 |
| [hoopR-nba-stats-data](https://github.com/sportsdataverse/hoopR-nba-stats-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2027 | `daily_nba_stats.yml` success 2026-12-21<br>`nba_models.yml` failure 2026-11-04<br>`annual_nba_stats_draft.yml` success 2026-10-12 | 0 | 0 | 0 | 0 |
| [wehoop-wbb-data](https://github.com/sportsdataverse/wehoop-wbb-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2027 | `daily_wbb.yml` success 2026-12-21<br>`weekly_wbb.yml` success 2026-12-20<br>`wbb_models_cron.yml` success 2026-12-20 | 0 | 0 | 0 | 0 |
| [ncaa-wbb-hoops-data](https://github.com/sportsdataverse/ncaa-wbb-hoops-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2027 | `ncaa_wbb_models.yml` no runs | 2 | 0 | 2 | 0 |
| [wehoop-wnba-data](https://github.com/sportsdataverse/wehoop-wnba-data) | idle | no | 2026-12-12 | 2026-12-21 | 2026 | `daily_wnba.yml` success 2026-12-15<br>`weekly_wnba.yml` success 2026-12-20<br>`annual_wnba_draft.yml` success 2026-05-30 | 0 | 0 | 0 | 0 |
| [wehoop-wnba-stats-data](https://github.com/sportsdataverse/wehoop-wnba-stats-data) | idle | no | 2026-12-11 | 2026-12-16 | 2026 | `daily_wnba_stats.yml` success 2026-12-13<br>`wnba_models.yml` no runs<br>`annual_wnba_stats_draft.yml` success 2026-05-30 | 0 | 0 | 0 | 0 |
| [fastRhockey-nhl-data](https://github.com/sportsdataverse/fastRhockey-nhl-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2027 | `daily_nhl_python.yml` disabled 2026-07-22<br>`nhl_model_pipeline.yml` failure 2026-11-12 | 1 | 0 | 0 | 0 |
| [fastRhockey-pwhl-data](https://github.com/sportsdataverse/fastRhockey-pwhl-data) | fresh | yes | 2026-12-21 | 2026-12-21 | 2027 | `daily_pwhl_python.yml` success 2026-12-21<br>`pwhl_xg_cron.yml` success 2026-12-20 | 1 | 0 | 1 | 0 |
| [baseballr-data](https://github.com/sportsdataverse/baseballr-data) | idle | no | 2026-12-05 | 2026-12-18 | 2026 | `mlb_models_cron.yml` success 2026-12-12 | 0 | 0 | 1 | 0 |
| [sdv-reference-data](https://github.com/sportsdataverse/sdv-reference-data) | fresh | yes | 2026-11-30 | 2026-11-30 | 2027 | — | 0 | 0 | 0 | 0 |

## Tag problems

Stale, empty and behind-the-current-season tags on the hub, and the open validation-harness ERRORs (`validation:drift` issues). A fresh producer can hide any of them.

| problem | tag | producer | newest asset | age (d) | window (d) | through season |
|---|---|---|---|---|---|---|
| stale | cfb_recruiting_proj | cfbfastR-cfb-data | 2026-08-06 | 137.5 | 12 | 2025 |
| behind the current season | cfb_recruiting_proj | cfbfastR-cfb-data | 2026-08-06 | 137.5 | 12 | 2025 |
| stale | ncaa_mbb_rapm_within_team | ncaa-mbb-hoops-data | 2026-08-24 | 119.7 | 14 | 2026 |
| behind the current season | ncaa_mbb_rapm_within_team | ncaa-mbb-hoops-data | 2026-08-24 | 119.7 | 14 | 2026 |
| stale | ncaa_wbb_rapm_within_team | ncaa-wbb-hoops-data | 2026-08-24 | 119.7 | 14 | 2026 |
| behind the current season | ncaa_wbb_rapm_within_team | ncaa-wbb-hoops-data | 2026-08-24 | 119.7 | 14 | 2026 |
| stale | ncaa_wbb_rapm | ncaa-wbb-hoops-data | 2026-08-24 | 119.4 | 14 | 2026 |
| behind the current season | ncaa_wbb_rapm | ncaa-wbb-hoops-data | 2026-08-24 | 119.4 | 14 | 2026 |
| stale | pwhl_shootout | fastRhockey-pwhl-data | 2026-10-08 | 74.2 | 10 | 2026 |
| behind the current season | pwhl_shootout | fastRhockey-pwhl-data | 2026-10-08 | 74.2 | 10 | 2026 |
| stale | ncaa_mfb_rosters | ncaa-mfb-football-data | 2026-10-27 | 55.1 | 12 | 2026 |
| stale | cfb_recruits | cfbfastR-cfb-data | 2026-12-02 | 19.1 | 12 | 2026 |
| stale | nhl_pregame_snapshots | fastRhockey-nhl-data | 2026-12-03 | 18.5 | 8 | 2027 |
| stale | cfb_poll_analytics | cfbfastR-cfb-data | 2026-12-06 | 14.9 | 12 | 2026 |
| stale | cfb_poll_week_summary | cfbfastR-cfb-data | 2026-12-06 | 14.9 | 12 | 2026 |
| stale | cfb_fpi_weekly | cfbfastR-cfb-data | 2026-12-08 | 13.7 | 12 | 2026 |
| behind the current season | mlb_savant_year_to_year | baseballr-data | 2026-12-16 | 5.6 | 7 | 2025 |

| harness issue | dataset | ERRORs | producer | updated |
|---|---|---|---|---|
| [sportsdataverse-py#415](https://github.com/sportsdataverse/sportsdataverse-py/issues/415) | cfb_model_pbp | 16 | cfbfastR-cfb-data | 2026-12-15 |
| [sportsdataverse-py#415](https://github.com/sportsdataverse/sportsdataverse-py/issues/415) | nfl_model_pbp | 1 | nfl-data | 2026-12-15 |

## Coverage: cron windows vs season

Public `schedule:` crons of each producer's update workflows, checked over the current (or last) season window: `longest gap` is the most days the season goes without a scheduled run. `drift` = a gap longer than the producer's window, so data cannot stay fresh on schedule alone; `no_public_cron` = nothing scheduled in public; `off_github` = publishing is driven partly or fully from outside public crons (reason shown), so this check vouches for nothing there; the public gap is still shown. A producer whose public crons are held to part of the season has its window shown. `unknown` = the workflows could not be read. `droplet:` = the worst state in sdv-orch's nightly report of the pipelines that publish the repo (`inactive_in_season`: nothing runs in season; `rollover_gap`, advisory: the season is past the registry's `season_max`, so a run whose `season_expr` fails would fall back to the old season); a pipeline producers.json gives its own season (`orch_windows`) is re-scored on it here and shows that window. Blind spots, so green does not overclaim: repository_dispatch chains are not read; no sdv-orch pipeline publishes sdv-reference-data: its off-GitHub runs are not read; season rollover is not checked for nba_stats, nhl_pregame, warehouse, wnba_stats (no season_expr result).

| producer | in season | cron window | window (d) | longest gap (d) | gap | crons from |
|---|---|---|---|---|---|---|
| cfbfastR-cfb-data | yes | off_github<br>droplet: ok | 12 | 1 | 2027-01-21 → 2027-01-22 | cfb_fpi_weekly.yml<br>cfb_model_pipeline.yml<br>cfb_recruiting_proj_cron.yml<br>espn_daily_snapshots.yml<br>off GitHub: a droplet cron publishes after each cfbfastR-cfb-raw scrape (daily_cfb.yml is a manual fallback) |
| cfbfastR-data | yes | ok | 12 | 8 | 2026-08-27 → 2026-09-05 | daily_cfb.yml |
| ncaa-mfb-football-data | yes | off_github<br>droplet: ok | 12 |  |  | —<br>off GitHub: dispatched by ncaa-mfb-football-raw after each scrape |
| nfl-data | yes | ok | 10 | 1 | 2027-01-27 → 2027-01-28 | espn_nfl_cron.yml<br>nfl_model_pipeline.yml<br>nfl_pbp_cron.yml<br>nfl_ratings_weekly.yml<br>nfl_rosters_players_cron.yml |
| nfl-ngs-data | yes | ok | 10 | 1 | 2027-02-16 → 2027-02-17 | daily_ngs.yml |
| hoopR-mbb-data | yes | ok<br>droplet: ok | 7 | 1 | 2027-04-07 → 2027-04-08 | daily_mbb.yml<br>mbb_models_cron.yml |
| ncaa-mbb-hoops-data | yes | off_github<br>droplet: ok | 14 | 156 | 2026-11-03 → 2027-04-08 | ncaa_mbb_models.yml<br>off GitHub: season builds come from ncaa-mbb-hoops-raw (stats.ncaa.org, scraped on the droplet) |
| hoopR-nba-data | yes | ok<br>droplet: ok | 8 | 1 | 2027-06-24 → 2027-06-25 | daily_nba.yml |
| hoopR-nba-stats-data | yes | off_github<br>droplet: ok | 8 | 1 | 2027-06-24 → 2027-06-25 | annual_nba_stats_draft.yml<br>daily_nba_stats.yml<br>off GitHub: the droplet runs the compile + publish processor (daily_nba_stats.yml is its CI twin) |
| wehoop-wbb-data | yes | ok<br>droplet: ok | 7 | 1 | 2027-04-07 → 2027-04-08 | daily_wbb.yml<br>wbb_models_cron.yml<br>weekly_wbb.yml |
| ncaa-wbb-hoops-data | yes | off_github<br>droplet: ok | 14 | 156 | 2026-11-03 → 2027-04-08 | ncaa_wbb_models.yml<br>off GitHub: season builds come from ncaa-wbb-hoops-raw (stats.ncaa.org, scraped on the droplet) |
| wehoop-wnba-data | no | off_github<br>droplet: ok | 7 | 1 | 2026-10-19 → 2026-10-20 | annual_wnba_draft.yml<br>daily_wnba.yml<br>weekly_wnba.yml<br>off GitHub: dispatched by wehoop-wnba-raw's droplet run |
| wehoop-wnba-stats-data | no | off_github<br>droplet: ok | 7 | 165 | 2026-05-08 → 2026-10-20 | annual_wnba_stats_draft.yml<br>off GitHub: daily_wnba_stats.yml runs on repository_dispatch from wehoop-wnba-stats-raw's cron |
| fastRhockey-nhl-data | yes | off_github<br>droplet: ok | 8 | 260 | 2026-10-07 → 2027-06-24 | nhl_model_pipeline.yml<br>off GitHub: sdv-orch on the droplet runs the Python processor (daily_nhl_python.yml is its CI twin) |
| fastRhockey-pwhl-data | yes | ok<br>droplet: ok | 10 | 1 | 2027-05-30 → 2027-05-31 | daily_pwhl_python.yml<br>pwhl_xg_cron.yml |
| baseballr-data | no | ok (public 03-26–11-02)<br>droplet: ok (ncaa_baseball judged 02-13–06-30) | 7 | 5 | 2026-03-26 → 2026-04-01 | mlb_models_cron.yml<br>off GitHub: college baseball comes from the droplet crontab's daily capture (sdv-orch pipeline ncaa_baseball) |
| sdv-reference-data | yes | off_github | 400 |  |  | —<br>off GitHub: manual: scripts/run_pipeline.sh |

New since the last run: none.

Cleared since the last run: stale:nba_stats_coaches.

## Red default-branch workflows

| repo | workflow | conclusion | last run | age (d) |
|---|---|---|---|---|
| BillPetti/baseballr | R-CMD-check | failure | [run](https://github.com/BillPetti/baseballr/actions/runs/50353551155) | 3.1 |
| sportsdataverse/cfb4th | R-CMD-check | failure | [run](https://github.com/sportsdataverse/cfb4th/actions/runs/50353166388) | 3.1 |
| sportsdataverse/cfb4th | R-hub | cancelled | [run](https://github.com/sportsdataverse/cfb4th/actions/runs/48930489645) | 9.6 |
| sportsdataverse/cfbfastR | R-hub | cancelled | [run](https://github.com/sportsdataverse/cfbfastR/actions/runs/48926919845) | 9.6 |
| sportsdataverse/cfbfastR-cfb-data | CFB Recruiting Projections | failure | [run](https://github.com/sportsdataverse/cfbfastR-cfb-data/actions/runs/47561247014) | 16.0 |
| sportsdataverse/cfbfastR-cfb-raw | Scrape CFB Raw Data | cancelled | [run](https://github.com/sportsdataverse/cfbfastR-cfb-raw/actions/runs/33256748632) | 114.2 |
| sportsdataverse/cfbplotR | R-CMD-check | failure | [run](https://github.com/sportsdataverse/cfbplotR/actions/runs/50352949256) | 3.1 |
| sportsdataverse/fastRhockey | R-hub | cancelled | [run](https://github.com/sportsdataverse/fastRhockey/actions/runs/48912954703) | 9.7 |
| sportsdataverse/fastRhockey | urlchecker | failure | [run](https://github.com/sportsdataverse/fastRhockey/actions/runs/46870955914) | 19.3 |
| sportsdataverse/fastRhockey-nhl-data | NHL xG Model Pipeline | failure | [run](https://github.com/sportsdataverse/fastRhockey-nhl-data/actions/runs/43147042866) | 39.7 |
| sportsdataverse/hoopR | R-CMD-check | failure | [run](https://github.com/sportsdataverse/hoopR/actions/runs/50352970545) | 3.1 |
| sportsdataverse/hoopR-mbb-data | Update MBB Data | failure | [run](https://github.com/sportsdataverse/hoopR-mbb-data/actions/runs/50844595678) | 0.1 |
| sportsdataverse/hoopR-nba-stats-data | NBA Model Datasets | failure | [run](https://github.com/sportsdataverse/hoopR-nba-stats-data/actions/runs/41791350576) | 47.5 |
| sportsdataverse/ncaa-wbb-hoops-raw | orphan-scripts | failure | [run](https://github.com/sportsdataverse/ncaa-wbb-hoops-raw/actions/runs/48698567884) | 10.7 |
| sportsdataverse/oddsapiR | R-CMD-check | failure | [run](https://github.com/sportsdataverse/oddsapiR/actions/runs/50353239234) | 3.1 |
| sportsdataverse/sdvmodels | pkgdown | cancelled | [run](https://github.com/sportsdataverse/sdvmodels/actions/runs/45522579185) | 26.8 |
| sportsdataverse/sdvmodels | test-coverage | cancelled | [run](https://github.com/sportsdataverse/sdvmodels/actions/runs/45522578899) | 26.8 |
| sportsdataverse/sportsdataverse-R | pkgdown | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-R/actions/runs/45522610199) | 26.8 |
| sportsdataverse/sportsdataverse-R | test-coverage | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-R/actions/runs/45522610121) | 26.8 |
| sportsdataverse/sportsdataverse-js | Live smoke | failure | [run](https://github.com/sportsdataverse/sportsdataverse-js/actions/runs/50877271192) | 0.0 |
| sportsdataverse/sportsdataverse-py | codegen | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/50878975991) | 0.0 |
| sportsdataverse/sportsdataverse-py | docs-deploy | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/50878975928) | 0.0 |
| sportsdataverse/sportsdataverse-py | docs-index | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/50878975965) | 0.0 |
| sportsdataverse/sportsdataverse-py | live tests | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/46370696734) | 21.5 |
| sportsdataverse/sportsdataverse-py | live-tests-cron | failure | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/50640805176) | 1.2 |
| sportsdataverse/sportsdataverse-py | quality | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/50878975923) | 0.0 |
| sportsdataverse/sportsdataverse-py | tests | cancelled | [run](https://github.com/sportsdataverse/sportsdataverse-py/actions/runs/50878975911) | 0.0 |
| sportsdataverse/sportypy | docs-deploy | cancelled | [run](https://github.com/sportsdataverse/sportypy/actions/runs/47776001526) | 14.5 |
| sportsdataverse/wehoop-wnba-data | Weekly R/Python Output Parity | failure | [run](https://github.com/sportsdataverse/wehoop-wnba-data/actions/runs/50867498499) | 0.0 |

## Open PRs (most idle first)

| repo | PR | author | age (d) | idle (d) | draft |
|---|---|---|---|---|---|
| sportsdataverse/sportyR | [#42](https://github.com/sportsdataverse/sportyR/pull/42) first push - bwf specification for badminton court | AimanFariz | 575.6 | 60.5 |  |
| BillPetti/baseballr | [#460](https://github.com/BillPetti/baseballr/pull/460) docs: show how to count tracked Statcast pitches per game | mgranados1525 | 16.9 | 16.5 |  |
| sportsdataverse/sportypy | [#13](https://github.com/sportsdataverse/sportypy/pull/13) fix: boundary filtering for constrained statistical plots | bensynapse | 99.2 | 14.5 |  |
| sportsdataverse/sportsdataverse-py | [#1670](https://github.com/sportsdataverse/sportsdataverse-py/pull/1670) docs(tutorials): weekly refresh of executed notebook pages | github-actions[bot] | 6.4 | 6.4 |  |
| sportsdataverse/cfbfastR-cfb-raw | [#50](https://github.com/sportsdataverse/cfbfastR-cfb-raw/pull/50) chore(deps): pin the CFB processor after the football attribution fixe | saiemgilani | 2.8 | 2.8 |  |
| sportsdataverse/cfbfastR-cfb-data | [#228](https://github.com/sportsdataverse/cfbfastR-cfb-data/pull/228) refactor(cfb): use the pinned drive points rule in both summary paths | saiemgilani | 2.8 | 2.8 |  |
| sportsdataverse/sdvplot-js | [#121](https://github.com/sportsdataverse/sdvplot-js/pull/121) chore(release): version packages | github-actions[bot] | 2.7 | 2.7 |  |
| sportsdataverse/sportsdataverse-py | [#1714](https://github.com/sportsdataverse/sportsdataverse-py/pull/1714) docs(nfl): capture the published CPOE attempt count and passing fixtur | saiemgilani | 2.4 | 2.4 | y |
| sportsdataverse/sportsdataverse-py | [#1729](https://github.com/sportsdataverse/sportsdataverse-py/pull/1729) feat(cfb): audit play-level score and model accounting | saiemgilani | 1.9 | 1.9 |  |
| sportsdataverse/sportsdataverse-py | [#1726](https://github.com/sportsdataverse/sportsdataverse-py/pull/1726) fix(cfb): reconcile mirrored possession changes with the next snap | saiemgilani | 1.9 | 1.9 |  |
| sportsdataverse/sportypy | [#52](https://github.com/sportsdataverse/sportypy/pull/52) build(deps-dev): bump the python-deps group with 2 updates | dependabot[bot] | 1.4 | 1.4 |  |
| sportsdataverse/sportsdataverse-py | [#1730](https://github.com/sportsdataverse/sportsdataverse-py/pull/1730) feat(pwhl): add ESPN scoreboard, game summary, teams, and standings | kkytmkmmk | 1.2 | 1.2 | y |
| saiemgilani/game-on-paper-app | [#894](https://github.com/saiemgilani/game-on-paper-app/pull/894) build(deps): bump @astrojs/cloudflare from 14.4.11 to 15.0.0 in /astro | dependabot[bot] | 1.2 | 1.2 |  |
| saiemgilani/game-on-paper-app | [#893](https://github.com/saiemgilani/game-on-paper-app/pull/893) build(deps-dev): bump eslint-plugin-astro from 1.7.0 to 3.2.3 in /astr | dependabot[bot] | 1.2 | 1.2 |  |
| saiemgilani/game-on-paper-app | [#892](https://github.com/saiemgilani/game-on-paper-app/pull/892) build(deps): bump the npm-minor-and-patch group in /astro with 6 updat | dependabot[bot] | 1.2 | 1.2 |  |
| saiemgilani/game-on-paper-app | [#891](https://github.com/saiemgilani/game-on-paper-app/pull/891) build(deps-dev): bump ruff from 0.15.17 to 0.17.7 in /python in the py | dependabot[bot] | 1.2 | 1.2 |  |
| saiemgilani/game-on-paper-app | [#890](https://github.com/saiemgilani/game-on-paper-app/pull/890) build(deps): bump astral-sh/setup-uv from 7.6.0 to 10.4.2 in the actio | dependabot[bot] | 1.2 | 1.2 |  |
| saiemgilani/game-on-paper-app | [#895](https://github.com/saiemgilani/game-on-paper-app/pull/895) fix(form): list only rows with a value to compare with | saiemgilani | 1.0 | 1.0 |  |
| sportsdataverse/sportsdataverse-py | [#1731](https://github.com/sportsdataverse/sportsdataverse-py/pull/1731) fix(cfb): place overtime rows in the overtime of their possession | shitrus | 0.8 | 0.6 |  |
| sportsdataverse/hoopR | [#315](https://github.com/sportsdataverse/hoopR/pull/315) feat(cbbd): CBBD 1.35.0 — 5 new wrappers, 2 drift params | saiemgilani | 0.3 | 0.3 |  |
| sportsdataverse/sportsdataverse-py | [#1728](https://github.com/sportsdataverse/sportsdataverse-py/pull/1728) fix(cfb): credit bundled two-point conversions before the kickoff | saiemgilani | 1.9 | 0.0 |  |
| sportsdataverse/sportsdataverse-py | [#1723](https://github.com/sportsdataverse/sportsdataverse-py/pull/1723) refactor(codegen): share ESPN schema capture selection | saiemgilani | 1.9 | 0.0 |  |
| sportsdataverse/sportsdataverse-py | [#1722](https://github.com/sportsdataverse/sportsdataverse-py/pull/1722) refactor(football): share passer and receiver name extraction | saiemgilani | 1.9 | 0.0 |  |
| sportsdataverse/sportsdataverse-py | [#1721](https://github.com/sportsdataverse/sportsdataverse-py/pull/1721) test(parsers): replay ABA captures in both output modes | saiemgilani | 1.9 | 0.0 |  |
| sportsdataverse/sportsdataverse-py | [#1720](https://github.com/sportsdataverse/sportsdataverse-py/pull/1720) fix(types): check football ID mapping and NFL summary adapters | saiemgilani | 2.0 | 0.0 |  |
| sportsdataverse/sportsdataverse-py | [#1719](https://github.com/sportsdataverse/sportsdataverse-py/pull/1719) chore(quality): protect twelve improved scoreboard metrics | saiemgilani | 2.0 | 0.0 |  |
| sportsdataverse/sportsdataverse-py | [#1718](https://github.com/sportsdataverse/sportsdataverse-py/pull/1718) test(docs): include narrative assertions in the PR guard | saiemgilani | 2.0 | 0.0 |  |
| sportsdataverse/nfl-data | [#134](https://github.com/sportsdataverse/nfl-data/pull/134) test(native-pbp): verify BAL-KC dropbacks against the nflverse capture | saiemgilani | 0.0 | 0.0 | y |

## Open issues

Stale = unassigned with no update for at least 7 days.

| repo | open issues | stale unassigned |
|---|---|---|
| sportsdataverse/sportsdataverse-data | 10 | 10 |
| sportsdataverse/sportsdataverse-py | 13 | 9 |
| sportsdataverse/cfbfastR-cfb-data | 9 | 8 |
| sportsdataverse/hoopR-nba-data | 7 | 7 |
| BillPetti/baseballr | 6 | 6 |
| sportsdataverse/sportyR | 5 | 5 |
| sportsdataverse/fastRhockey-nhl-data | 5 | 5 |
| sportsdataverse/hoopR-nba-stats-data | 5 | 4 |
| sportsdataverse/wehoop-wnba-data | 4 | 4 |
| sportsdataverse/wehoop-wbb-data | 4 | 4 |
| sportsdataverse/hoopR-mbb-data | 3 | 3 |
| saiemgilani/game-on-paper-app | 3 | 3 |
| sportsdataverse/hoopR | 3 | 2 |
| sportsdataverse/.github | 5 | 2 |
| sportsdataverse/softballR | 2 | 2 |
| sportsdataverse/wehoop-wnba-stats-data | 2 | 2 |
| sportsdataverse/hoopR-nba-stats-raw | 2 | 2 |
| sportsdataverse/nfl-data | 4 | 2 |
| sportsdataverse/ncaa-mbb-hoops-data | 2 | 2 |
| sportsdataverse/cfbfastR | 1 | 1 |
| sportsdataverse/cfbfastR-data | 1 | 1 |
| sportsdataverse/sportsdataverse-R | 1 | 1 |
| sportsdataverse/fastRhockey | 1 | 1 |
| sportsdataverse/sportypy | 1 | 1 |
| sportsdataverse/baseballr-data | 1 | 1 |
| sportsdataverse/softballR-data | 1 | 1 |
| sportsdataverse/sdvmodels | 1 | 1 |
| sportsdataverse/ncaa-wbb-hoops-data | 1 | 1 |
| sportsdataverse/ncaa-mfb-football-data | 1 | 1 |
| sportsdataverse/sportsdataverse-js | 1 | 0 |
| sportsdataverse/ncaa-mfb-football-raw | 1 | 0 |
| sportsdataverse/sdv-reference-data | 1 | 0 |

## Release-asset freshness (data producers)

| repo | latest tag | releases | newest asset | age (d) | last push (d) |
|---|---|---|---|---|---|
| sportsdataverse/nfl-data | nfl4th_oracle | 1 | 2026-12-15T13:56 | 6.2 | 2.0 |
| sportsdataverse/hoopR-nba-stats-raw | nba-stats-raw-json | 1 | 2026-10-11T15:55 | 71.1 | 0.3 |
| sportsdataverse/wehoop-wnba-stats-raw | wnba-stats-raw-json | 1 | 2026-07-29T21:35 | 144.9 | 8.5 |
| sportsdataverse/amf-location-data | amf_tracking_parquet | 2 | 2024-11-18T08:20 | 763.5 | 10.7 |
| sportsdataverse/sportsdataverse-data | yahoo_nfl_transactions | 498 | 2026-12-21T18:27 | 0.0 | 0.5 |
| sportsdataverse/cfbfastR-cfb-data | espn_cfb_team_box | 19 |  | None | 0.4 |

## Package repos — latest release

| repo | latest tag | published | last push (d) |
|---|---|---|---|
| BillPetti/baseballr | v2.0.0 | 2026-08-27 | 10.3 |
| sportsdataverse/cfb4th | model_archive | 2026-10-09 | 0.2 |
| sportsdataverse/cfbfastR | v3.0.0 | 2026-08-27 | 0.2 |
| sportsdataverse/cfbseedR | v0.3.0 | 2026-11-30 | 0.2 |
| sportsdataverse/fastRhockey | v1.0.0 | 2026-08-27 | 0.2 |
| sportsdataverse/hoopR | v3.1.0 | 2026-08-27 | 0.2 |
| sportsdataverse/oddsapiR | v1.0.1 | 2026-08-28 | 0.2 |
| sportsdataverse/sdv-data-api | api-v1.0.0 | 2026-12-12 | 9.8 |
| sportsdataverse/sdvplot | v0.3.0 | 2026-12-07 | 0.2 |
| sportsdataverse/sdvplot-js | @sportsdataverse/sporty@0.3.0 | 2026-12-07 | 0.2 |
| sportsdataverse/sdvplotR | sdvplotr_infrastructure | 2026-09-26 | 0.1 |
| sportsdataverse/sportsdataverse-js | v4.0.0 | 2026-10-09 | 0.2 |
| sportsdataverse/sportsdataverse-py | v0.2.0 | 2026-12-11 | 0.0 |
| sportsdataverse/sportyR | v2.4.6 | 2026-11-30 | 0.2 |
| sportsdataverse/sportypy | v1.3.0 | 2026-12-07 | 0.2 |
| sportsdataverse/wehoop | v3.0.0 | 2026-08-27 | 0.2 |

## Unmapped release tags

26 `sportsdataverse/sportsdataverse-data` tags have no producer in `producers.json` (unattributed on purpose until the publishing code is found; never guessed).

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
- `espn_wbb_event_odds`
- `espn_mlb_transactions`
- `espn_nhl_transactions`
- `espn_mbb_coaches`
- `espn_mlb_coaches`
- `espn_nhl_coaches`
- `espn_wbb_coaches`
- `espn_mbb_futures`
- `espn_mlb_futures`
- `espn_nhl_futures`
- `espn_mbb_event_odds`
- `espn_nhl_event_odds`
- `yahoo_nfl_injuries`
- `yahoo_nba_odds`
- `yahoo_nfl_odds`
- `yahoo_nfl_transactions`

## Warnings

Config and collection problems found by this run.

- sportsdataverse/sdvplotR carried forward from the previous snapshot (GhError: gh api repos/sportsdataverse/sdvplotR/actions/runs?branch=main&per_page=100: gh: Server Error (HTTP 502))

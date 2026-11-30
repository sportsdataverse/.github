_PLAYER_STATS_SCHEMA: dict[str, pl.DataType] = {
    "player_id": pl.String,
    "player_name": pl.String,
    "player_display_name": pl.String,
    "position": pl.String,
    "position_group": pl.String,
    "headshot_url": pl.String,
    "recent_team": pl.String,
    "season": pl.Int32,
    "week": pl.Int32,
    "season_type": pl.String,
    "opponent_team": pl.String,
    "completions": pl.Int32,
    "attempts": pl.Int32,
    "passing_yards": pl.Float64,
    "passing_tds": pl.Int32,
    "interceptions": pl.Float64,
    "sacks": pl.Float64,
    "sack_yards": pl.Float64,
    "sack_fumbles": pl.Int32,
    "sack_fumbles_lost": pl.Int32,
    "passing_air_yards": pl.Float64,
    "passing_yards_after_catch": pl.Float64,
    "passing_first_downs": pl.Float64,
    "passing_epa": pl.Float64,
    "passing_2pt_conversions": pl.Int32,
    "pacr": pl.Float64,
    "dakota": pl.Float64,
    "carries": pl.Int32,
    "rushing_yards": pl.Float64,
    "rushing_tds": pl.Int32,
    "rushing_fumbles": pl.Float64,
    "rushing_fumbles_lost": pl.Float64,
    "rushing_first_downs": pl.Float64,
    "rushing_epa": pl.Float64,
    "rushing_2pt_conversions": pl.Int32,
    "receptions": pl.Int32,
    "targets": pl.Int32,
    "receiving_yards": pl.Float64,
    "receiving_tds": pl.Int32,
    "receiving_fumbles": pl.Float64,
    "receiving_fumbles_lost": pl.Float64,
    "receiving_air_yards": pl.Float64,
    "receiving_yards_after_catch": pl.Float64,
    "receiving_first_downs": pl.Float64,
    "receiving_epa": pl.Float64,
    "receiving_2pt_conversions": pl.Int32,
    "racr": pl.Float64,
    "target_share": pl.Float64,
    "air_yards_share": pl.Float64,
    "wopr": pl.Float64,
    "special_teams_tds": pl.Float64,
    "fantasy_points": pl.Float64,
    "fantasy_points_ppr": pl.Float64,
}

_PLAYER_STATS_KICKING_SCHEMA: dict[str, pl.DataType] = {
    "season": pl.Int32,
    "week": pl.Int32,
    "season_type": pl.String,
    "player_id": pl.String,
    "team": pl.String,
    "player_name": pl.String,
    "player_display_name": pl.String,
    "position": pl.String,
    "position_group": pl.String,
    "headshot_url": pl.String,
    "fg_made": pl.Int32,
    "fg_att": pl.Float64,
    "fg_missed": pl.Int32,
    "fg_blocked": pl.Int32,
    "fg_long": pl.Float64,
    "fg_pct": pl.Float64,
    "fg_made_0_19": pl.Int32,
    "fg_made_20_29": pl.Int32,
    "fg_made_30_39": pl.Int32,
    "fg_made_40_49": pl.Int32,
    "fg_made_50_59": pl.Int32,
    "fg_made_60_": pl.Int32,
    "fg_missed_0_19": pl.Int32,
    "fg_missed_20_29": pl.Int32,
    "fg_missed_30_39": pl.Int32,
    "fg_missed_40_49": pl.Int32,
    "fg_missed_50_59": pl.Int32,
    "fg_missed_60_": pl.Int32,
    "fg_made_list": pl.String,
    "fg_missed_list": pl.String,
    "fg_blocked_list": pl.String,
    "fg_made_distance": pl.Float64,
    "fg_missed_distance": pl.Float64,
    "fg_blocked_distance": pl.Float64,
    "pat_made": pl.Int32,
    "pat_att": pl.Float64,
    "pat_missed": pl.Int32,
    "pat_blocked": pl.Int32,
    "pat_pct": pl.Float64,
    "gwfg_att": pl.Int32,
    "gwfg_distance": pl.Float64,
    "gwfg_made": pl.Int32,
    "gwfg_missed": pl.Int32,
    "gwfg_blocked": pl.Int32,
}


def load_nfl_player_stats(
    seasons: List[int] | None = None, kicking=False, return_as_pandas=False, *, source: str = "nflverse"
) -> pl.DataFrame:
    """Load NFL player stats data

    Week-level player stats. For the default ``source="nflverse"`` this reads the
    live ``stats_player`` release (``stats_player_week_{season}.parquet``, one
    asset per season, 1999-2026) -- **not** the combined ``player_stats.parquet``,
    which nflverse froze in 2025-05 and which therefore ends at season 2024.

    The weekly release is a 150-column superset of the old combined file. To keep
    every downstream consumer working, the output is reconciled to ONE stable
    schema -- the legacy column set, in the legacy order, at the legacy dtypes:

    * **Renamed back:** ``team`` -> ``recent_team``, ``passing_interceptions`` ->
      ``interceptions``, ``sacks_suffered`` -> ``sacks``.
    * **Sign-flipped:** ``sack_yards_lost`` (negative upstream) is negated into
      ``sack_yards`` (positive yards lost), matching the legacy frame.
    * **Kept null:** ``dakota`` is no longer published upstream; the column
      remains, all-null, so the column set does not move.
    * **Dropped:** the ~100 added columns (``def_*``, ``pt_*``, punt/kickoff
      returns, yardage buckets, ``game_id``, ``passing_cpoe``, ...) are not
      emitted. ``kicking=True`` returns the legacy kicking contract, which the
      weekly release still carries in full (44/44 columns).
    * **Rows:** a row is kept when at least one contracted stat is non-zero, so
      the weekly release's defensive / offensive-line rows -- which have no
      column to land in under this contract -- do not arrive as all-null noise.

    Args:
        seasons (list): Seasons to load. 1999 is the earliest available season.
            ``None`` (the default) loads the current season, ``True`` every published
            season from 1999, and ``[]`` an empty frame (no request); nflreadpy's
            contract (``None`` used to load every season from 1999).
        kicking (bool): If True, load kicking stats. If False, load all other stats.
        return_as_pandas (bool): If True, returns a pandas dataframe. If False, returns a polars dataframe.
        source (str): Which player-stats release to read.
            ``"nflverse"`` (the default, also accepts ``None``) returns the
            nflverse published ``stats_player`` weekly release, reconciled to the
            legacy schema described above. ``"sportsdataverse"`` / ``"sdv"``
            returns the SDV-native ``nfl_player_stats`` release built by
            :func:`sportsdataverse.nfl.build_nfl_player_stats` from SDV-native
            play-by-play (1999-present, week-level, REG+POST) with its own
            columns, season-filtered but otherwise untouched. Any other value
            raises ``ValueError``.

    Returns:
        pl.DataFrame: Polars dataframe containing player stats. ``seasons=[]`` gives
        the contracted columns with no rows (nflverse source) or an empty frame with
        no columns (SDV source).

    Raises:
        SeasonNotFoundError: If any requested season is less than 1999.
        TypeError: If ``seasons`` is ``False`` -- the first positional argument used
            to be ``kicking``, so ``load_nfl_player_stats(False)`` is rejected loudly.
            ``True`` is nflreadpy's "every season".
        ValueError: If ``source`` is not one of ``"nflverse"``, ``None``,
            ``"sportsdataverse"``, or ``"sdv"``; or if ``kicking=True`` is
            combined with the SDV source (the SDV play-by-play surface lacks a
            ``kicker_player_id``, so kicking stats are nflverse-only).

    Note:
        ``kicking=True`` is **not available** for the SDV source: the SDV-native
        play-by-play does not carry ``kicker_player_id``, so kicking aggregates
        cannot be rebuilt. Request kicking stats from the default nflverse source
        instead.

    Example:
        Quick start (offense / defense / special teams)::

            from sportsdataverse.nfl import load_nfl_player_stats
            stats = load_nfl_player_stats()
            stats.shape

        SDV-native player stats (week-level, built from SDV play-by-play)::

            stats_sdv = load_nfl_player_stats(source="sdv")
            stats_sdv.select(["season", "week", "player_id", "attempts"]).head()

        Kicking-only stats (nflverse source only)::

            kicking = load_nfl_player_stats(seasons=[2025], kicking=True)

        A single season (2025 and 2026 live only in the weekly release)::

            stats_2025 = load_nfl_player_stats(seasons=[2025])

        See Also:
            * `nflverse`_ -- full data ecosystem (R + Python)
            * `nflreadpy`_ -- direct nflverse Python bindings

        .. _nflverse: https://nflverse.nflverse.com
        .. _nflreadpy: https://github.com/nflverse/nflreadpy
    """
    if seasons is False:
        raise TypeError(
            "load_nfl_player_stats() takes `seasons` first; `kicking` is no longer positional. "
            "Call load_nfl_player_stats(kicking=True) instead."
        )
    if source in ("sportsdataverse", "sdv"):
        if kicking is True:
            raise ValueError(
                "kicking=True is not available for source='sdv': the SDV-native "
                "play-by-play lacks kicker_player_id, so kicking stats cannot be "
                "rebuilt. Use the default source='nflverse' for kicking stats."
            )
        # One combined parquet with its own (non-legacy) columns -- post-filter.
        season_list = _nfl_season_list(seasons, 1999)
        data = pl.DataFrame() if season_list == [] else _fetch_release_parquet(NFL_SDV_PLAYER_STATS_URL)
        if "season" in data.columns and season_list is not None:
            data = data.filter(pl.col("season").is_in(season_list))
        return data.to_pandas(use_pyarrow_extension_array=True) if return_as_pandas else data
    if source not in ("nflverse", None):
        raise ValueError(f"Invalid source {source!r}; expected one of 'nflverse', None, 'sportsdataverse', or 'sdv'.")

    frames = [
        _player_stats_to_legacy(raw, kicking=kicking)
        for raw in _fetch_nfl_seasons(seasons, 1999, lambda s: NFL_PLAYER_STATS_WEEK_URL.format(season=s))
    ]
    schema = _PLAYER_STATS_KICKING_SCHEMA if kicking else _PLAYER_STATS_SCHEMA
    # Every frame is already at the one contracted schema, so a plain concat is
    # enough -- no diagonal union that could reintroduce an upstream column.
    data = pl.concat(frames) if frames else pl.DataFrame(schema=schema)
    return data.to_pandas(use_pyarrow_extension_array=True) if return_as_pandas else data

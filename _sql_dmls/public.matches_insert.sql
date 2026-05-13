INSERT INTO public.matches (
    id,
	match_id,
    match_date,
    competition_id,
    competition_name,
    season_id,
    season_name,
    home_team_id,
    home_team_name,
    away_team_id,
    away_team_name,
    home_score,
    away_score
)
SELECT
	 id,
	(data ->> 'match_id')::INT8,
    (data ->> 'match_date')::DATE,
    (data ->> 'competition_id')::INT8,
    data ->> 'competition_name',
    (data ->> 'season_id')::INT8,
    data ->> 'season_name',
    (data ->> 'home_team_id')::INT8,
    data ->> 'home_team_name',
    (data ->> 'away_team_id')::INT8,
    data ->> 'away_team_name',
    (data ->> 'home_score')::INT8,
    (data ->> 'away_score')::INT8
FROM stg.matches
;
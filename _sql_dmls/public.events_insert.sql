INSERT INTO public.events (
    id,
    event_id,
    match_id,
    event_type,
    event_index,
    period,
    event_timestamp,
    play_pattern,
    position,
    related_events,
    location_x,
    location_y,
    end_location_x,
    end_location_y,
    length,
    angle,
    height,
    body_part,
    is_cut_back,
    is_cross,
    outcome,
    is_first_time,
    technique,
    shot_type,
    xg,
    team,
    player
)
SELECT
    id,
    (data ->> 'id')::UUID,
    (data ->> 'match_id')::INT8,
    data ->> 'event_type',
    (data ->> 'index')::INT8,
    (data ->> 'period')::INT8,
    (data ->> 'timestamp')::TIME,
    data ->> 'play_pattern',
    data ->> 'position',
    -- UUID
	CASE 
	    WHEN jsonb_typeof(data -> 'related_events') = 'array'
	    THEN ARRAY(
	        SELECT jsonb_array_elements_text(data -> 'related_events')::UUID
	    )
	    ELSE NULL
	end,
    -- location
    CASE WHEN data ? 'location'
            THEN (data -> 'location' ->> 0)::FLOAT8
         ELSE NULL
    END,
    CASE WHEN data ? 'location'
            THEN (data -> 'location' ->> 1)::FLOAT8
         ELSE NULL
    END,
    -- end_location
    CASE WHEN data ? 'end_location'
            THEN (data -> 'end_location' ->> 0)::FLOAT8
         ELSE NULL
    END,
    CASE WHEN data ? 'end_location'
            THEN (data -> 'end_location' ->> 1)::FLOAT8
         ELSE NULL
    END,
    (data ->> 'length')::FLOAT8,
    (data ->> 'angle')::FLOAT8,
    data ->> 'height',
    data ->> 'body_part',
    (data ->> 'is_cut_back')::BOOL,
    (data ->> 'is_cross')::BOOL,
    data ->> 'outcome',
    (data ->> 'is_first_time')::BOOL,
    data ->> 'technique',
    data ->> 'shot_type',
    (data ->> 'xg')::FLOAT8,
    data ->> 'team',
    data ->> 'player'
FROM stg.events;

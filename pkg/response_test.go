package main

import (
	"context"
	"encoding/json"
	"testing"
	"time"

	"github.com/grafana/grafana-plugin-sdk-go/data"
	"github.com/stretchr/testify/require"
)

// TestToFramesWithTimeStampAndLabels verifies that 3-field queries
// (time, category/label, value) are processed correctly:
// - The timestamp column should be used only for timestamps, not as a data field
// - The label column should be used for series naming, not as a data field
// - Only the value column should appear in the data frames
// This is a regression test for issue #500 ($lttb dashboards broken after issue #832 changes)
func TestToFramesWithTimeStampAndLabels(t *testing.T) {
	r := &Response{
		ctx: context.Background(),
		Meta: []*FieldMeta{
			{Name: "event_time", Type: "DateTime"},
			{Name: "category", Type: "String"},
			{Name: "requests", Type: "Float64"},
		},
		Data: []map[string]interface{}{
			{"event_time": "2024-01-15 10:00:00", "category": "web", "requests": 150.0},
			{"event_time": "2024-01-15 10:00:00", "category": "api", "requests": 300.0},
			{"event_time": "2024-01-15 11:00:00", "category": "web", "requests": 200.0},
			{"event_time": "2024-01-15 11:00:00", "category": "api", "requests": 350.0},
		},
	}

	query := &Query{RefId: "A"}
	fetchTZ := func(ctx context.Context) *time.Location { return time.UTC }

	frames, err := r.toFrames(query, fetchTZ)
	if err != nil {
		t.Fatalf("toFrames returned error: %v", err)
	}

	// Should have 2 frames: one for "web" and one for "api"
	if len(frames) != 2 {
		t.Fatalf("expected 2 frames, got %d", len(frames))
	}

	for _, frame := range frames {
		// Each frame should have exactly 2 fields: timestamp + value
		if len(frame.Fields) != 2 {
			t.Errorf("frame %q: expected 2 fields (timestamp + value), got %d", frame.Name, len(frame.Fields))
		}

		// First field should be the timestamp
		if frame.Fields[0].Name != "event_time" {
			t.Errorf("frame %q: expected first field to be 'event_time', got %q", frame.Name, frame.Fields[0].Name)
		}

		// Second field should be "requests", NOT "event_time" or "category"
		valueFieldName := frame.Fields[1].Name
		if valueFieldName == "event_time" {
			t.Errorf("frame %q: timestamp column 'event_time' leaked into data fields", frame.Name)
		}
		if valueFieldName == "category" {
			t.Errorf("frame %q: label column 'category' leaked into data fields", frame.Name)
		}

		// Verify the value field contains numeric data (Float64), not DateTime strings
		if frame.Fields[1].Len() != 2 {
			t.Errorf("frame %q: expected 2 data points, got %d", frame.Name, frame.Fields[1].Len())
		}
	}
}

// TestToFramesWithTimeStampNoLabels verifies that 2-field queries
// (time, value) work correctly without label fields
func TestToFramesWithTimeStampNoLabels(t *testing.T) {
	r := &Response{
		ctx: context.Background(),
		Meta: []*FieldMeta{
			{Name: "event_time", Type: "DateTime"},
			{Name: "requests", Type: "Float64"},
		},
		Data: []map[string]interface{}{
			{"event_time": "2024-01-15 10:00:00", "requests": 150.0},
			{"event_time": "2024-01-15 11:00:00", "requests": 200.0},
		},
	}

	query := &Query{RefId: "A"}
	fetchTZ := func(ctx context.Context) *time.Location { return time.UTC }

	frames, err := r.toFrames(query, fetchTZ)
	if err != nil {
		t.Fatalf("toFrames returned error: %v", err)
	}

	if len(frames) != 1 {
		t.Fatalf("expected 1 frame, got %d", len(frames))
	}

	frame := frames[0]
	if len(frame.Fields) != 2 {
		t.Errorf("expected 2 fields, got %d", len(frame.Fields))
	}

	if frame.Fields[0].Name != "event_time" {
		t.Errorf("expected first field 'event_time', got %q", frame.Fields[0].Name)
	}
	if frame.Fields[1].Name != "requests" {
		t.Errorf("expected second field 'requests', got %q", frame.Fields[1].Name)
	}
	if frame.Fields[1].Len() != 2 {
		t.Errorf("expected 2 data points, got %d", frame.Fields[1].Len())
	}
}

var fetchUTC = func(ctx context.Context) *time.Location { return time.UTC }

// TestToFramesTable covers the table branch (no timestamp column in Meta),
// a single frame with columns in SELECT order (#820) and UInt64 precision above 2^53
func TestToFramesTable(t *testing.T) {
	r := &Response{
		ctx:  context.Background(),
		Meta: []*FieldMeta{{Name: "name", Type: "String"}, {Name: "big", Type: "UInt64"}, {Name: "cnt", Type: "UInt32"}},
		Data: []map[string]interface{}{
			{"name": "a", "big": json.Number("9007199254740993"), "cnt": json.Number("3")},
			{"name": "b", "big": json.Number("1"), "cnt": json.Number("4")},
		},
	}
	frames, err := r.toFrames(&Query{RefId: "A"}, fetchUTC)
	require.NoError(t, err)
	require.Len(t, frames, 1)
	frame := frames[0]
	require.Equal(t, "A", frame.RefID)
	require.Equal(t, []string{"name", "big", "cnt"}, []string{frame.Fields[0].Name, frame.Fields[1].Name, frame.Fields[2].Name})
	require.Equal(t, 2, frame.Rows())
	require.Equal(t, data.FieldTypeString, frame.Fields[0].Type())
	require.Equal(t, data.FieldTypeString, frame.Fields[1].Type())
	require.Equal(t, "9007199254740993", frame.Fields[1].At(0))
	require.Equal(t, data.TimeSeriesTypeNot, frame.TimeSeriesSchema().Type)
}

// TestToFramesTimeSeriesFrameType covers which time series responses declare timeseries-multi (#820)
func TestToFramesTimeSeriesFrameType(t *testing.T) {
	const ts = "2024-01-15 10:00:00"
	testCases := []struct {
		name           string
		meta           []*FieldMeta
		row            map[string]interface{}
		expectedFrames int
		expectedMulti  bool
	}{
		{
			"time and one value column stay untyped",
			[]*FieldMeta{{Name: "t", Type: "DateTime"}, {Name: "c", Type: "UInt32"}},
			map[string]interface{}{"t": ts, "c": json.Number("1")},
			1, false,
		},
		{
			"label column",
			[]*FieldMeta{{Name: "t", Type: "DateTime"}, {Name: "service", Type: "LowCardinality(String)"}, {Name: "c", Type: "UInt32"}},
			map[string]interface{}{"t": ts, "service": "web", "c": json.Number("1")},
			1, true,
		},
		{
			"two value columns",
			[]*FieldMeta{{Name: "t", Type: "DateTime"}, {Name: "c", Type: "UInt32"}, {Name: "a", Type: "Nullable(Float64)"}},
			map[string]interface{}{"t": ts, "c": json.Number("1"), "a": 2.5},
			2, true,
		},
		{
			"series from $columns",
			[]*FieldMeta{{Name: "t", Type: "DateTime"}, {Name: "garr", Type: "Array(Tuple(String, Float64))"}},
			map[string]interface{}{"t": ts, "garr": []interface{}{[]interface{}{"web", 1.0}}},
			1, true,
		},
		{
			"UInt64 above 2^53 is a string value and stays untyped",
			[]*FieldMeta{{Name: "t", Type: "DateTime"}, {Name: "big", Type: "UInt64"}, {Name: "c", Type: "UInt32"}},
			map[string]interface{}{"t": ts, "big": json.Number("9007199254740993"), "c": json.Number("1")},
			2, false,
		},
	}
	for _, tc := range testCases {
		t.Run(tc.name, func(t *testing.T) {
			r := &Response{ctx: context.Background(), Meta: tc.meta, Data: []map[string]interface{}{tc.row}}
			frames, err := r.toFrames(&Query{RefId: "A"}, fetchUTC)
			require.NoError(t, err)
			require.Len(t, frames, tc.expectedFrames)
			for _, frame := range frames {
				if tc.expectedMulti {
					// TypeVersion stays zero so that Grafana alerting keeps its non-dataplane conversion
					require.Equal(t, &data.FrameMeta{Type: data.FrameTypeTimeSeriesMulti}, frame.Meta)
				} else {
					require.Nil(t, frame.Meta)
				}
			}
		})
	}
}

func TestToFramesWithTimeStampSeriesFromMacros(t *testing.T) {
	r := &Response{
		ctx: context.Background(),
		Meta: []*FieldMeta{
			{Name: "t", Type: "DateTime"},
			{Name: "garr", Type: "Array(Tuple(String, Float64))"},
		},
		Data: []map[string]interface{}{
			{"t": "2024-01-15 10:00:00", "garr": []interface{}{
				[]interface{}{"web", 1.0},
				[]interface{}{nil, 2.0},
			}},
		},
	}
	frames, err := r.toFrames(&Query{RefId: "B"}, fetchUTC)
	require.NoError(t, err)
	require.Len(t, frames, 2)
	values := map[string]float64{}
	for _, frame := range frames {
		require.Len(t, frame.Fields, 2)
		values[frame.Fields[1].Name] = frame.Fields[1].At(0).(float64)
	}
	// nil label becomes a "null" series
	require.Equal(t, map[string]float64{"web": 1.0, "null": 2.0}, values)
}

func TestToFramesWithTimeStampSeriesFromMacrosErrors(t *testing.T) {
	meta := []*FieldMeta{
		{Name: "t", Type: "DateTime"},
		{Name: "garr", Type: "Array(Tuple(String, Float64))"},
	}
	testCases := []struct {
		name        string
		garr        interface{}
		expectedErr string
	}{
		{"malformed tuple", []interface{}{"bad"}, "unable to parse data section type=string"},
		{"malformed array", "bad", "unable to parse data section name=garr type=string"},
	}
	for _, tc := range testCases {
		t.Run(tc.name, func(t *testing.T) {
			r := &Response{
				ctx:  context.Background(),
				Meta: meta,
				Data: []map[string]interface{}{{"t": "2024-01-15 10:00:00", "garr": tc.garr}},
			}
			_, err := r.toFrames(&Query{RefId: "B"}, fetchUTC)
			require.ErrorContains(t, err, tc.expectedErr)
		})
	}
}

func TestToFramesTimestampParseError(t *testing.T) {
	r := &Response{
		ctx:  context.Background(),
		Meta: []*FieldMeta{{Name: "t", Type: "Nullable(UInt64)"}, {Name: "v", Type: "Float64"}},
		Data: []map[string]interface{}{{"t": nil, "v": 1.0}},
	}
	_, err := r.toFrames(&Query{RefId: "C"}, fetchUTC)
	require.ErrorContains(t, err, "Unexpected type from ParseValue of field t")
}

// TestToFramesUInt64Timestamp covers the "t" UInt64 millisecond timestamp column
func TestToFramesUInt64Timestamp(t *testing.T) {
	r := &Response{
		ctx:  context.Background(),
		Meta: []*FieldMeta{{Name: "t", Type: "UInt64"}, {Name: "v", Type: "Float64"}},
		Data: []map[string]interface{}{{"t": json.Number("1705312800000"), "v": 1.5}},
	}
	frames, err := r.toFrames(&Query{RefId: "D"}, fetchUTC)
	require.NoError(t, err)
	require.Len(t, frames, 1)
	require.Equal(t, data.FieldTypeTime, frames[0].Fields[0].Type())
	require.Equal(t, time.UnixMilli(1705312800000).UTC(), frames[0].Fields[0].At(0).(time.Time).UTC())
	require.Equal(t, 1.5, frames[0].Fields[1].At(0))
}

func TestAnalyzeColumnPrecisionNeeds(t *testing.T) {
	r := &Response{
		Data: []map[string]interface{}{
			{"a": json.Number("9007199254740993"), "b": json.Number("5"), "skip": json.Number("1")},
			{"a": json.Number("1"), "b": json.Number("-9007199254740993")},
		},
	}
	needs := r.analyzeColumnPrecisionNeeds(map[string]string{
		"a": "Nullable(UInt64)",
		"b": "LowCardinality(Int64)",
	})
	require.True(t, needs["a"], "unsafe UInt64 must keep string precision")
	require.True(t, needs["b"], "unsafe negative Int64 must keep string precision")
	_, tracked := needs["skip"]
	require.False(t, tracked, "columns without known integer type are not tracked")
}

func TestToFramesDateTimeTimeZoneAndPrecision(t *testing.T) {
	ny := ParseTimeZone("America/New_York")
	gmtPlus3 := ParseTimeZone("Etc/GMT+3")

	tests := []struct {
		name      string
		fieldType string
		raw       string
		want      time.Time
	}{
		{
			name:      "DateTime with timezone",
			fieldType: "DateTime('America/New_York')",
			raw:       "2024-01-15 10:00:00",
			want:      time.Date(2024, 1, 15, 10, 0, 0, 0, ny),
		},
		{
			name:      "DateTime64(3) with timezone",
			fieldType: "DateTime64(3, 'America/New_York')",
			raw:       "2024-01-15 10:00:00.123",
			want:      time.Date(2024, 1, 15, 10, 0, 0, 123000000, ny),
		},
		{
			name:      "DateTime64(9) with timezone",
			fieldType: "DateTime64(9, 'America/New_York')",
			raw:       "2024-01-15 10:00:00.123456789",
			want:      time.Date(2024, 1, 15, 10, 0, 0, 123456789, ny),
		},
		{
			name:      "DateTime64(6) with Etc/GMT+3",
			fieldType: "DateTime64(6, 'Etc/GMT+3')",
			raw:       "2024-01-15 10:00:00.123456",
			want:      time.Date(2024, 1, 15, 10, 0, 0, 123456000, gmtPlus3),
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := &Response{
				ctx: context.Background(),
				Meta: []*FieldMeta{
					{Name: "event_time", Type: tt.fieldType},
					{Name: "v", Type: "Float64"},
				},
				Data: []map[string]interface{}{
					{"event_time": tt.raw, "v": 1.0},
				},
			}
			frames, err := r.toFrames(&Query{RefId: "A"}, fetchUTC)
			require.NoError(t, err)
			require.Len(t, frames, 1)
			got := frames[0].Fields[0].At(0).(time.Time)
			require.True(t, tt.want.Equal(got), "expected %v, got %v", tt.want, got)
		})
	}
}

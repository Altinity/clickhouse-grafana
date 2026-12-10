import React, {useEffect, useRef, useState} from 'react';
import {CoreApp, QueryEditorProps} from '@grafana/data';
import {CHDataSource} from '../../datasource/datasource';
import {CHDataSourceOptions, CHQuery, DatasourceMode, EditorMode} from '../../types/types';
import {QueryHeader} from './components/QueryHeader/QueryHeader';
import {QueryTextEditor} from './components/QueryTextEditor/QueryTextEditor';
import {QueryBuilder} from './components/QueryBuilder/QueryBuilder';
import {Alert} from '@grafana/ui';
import {useQueryState} from './hooks/useQueryState';
import {useFormattedData} from './hooks/useFormattedData';
import {useAutocompleteData} from './hooks/useAutocompletionData';
import {initializeQueryDefaults, initializeQueryDefaultsForVariables} from './helpers/initializeQueryDefaults';
import {getAdhocFilters} from './helpers/getAdHocFilters';
import {detectVariableMacroIntersections, createVariableMacroConflictWarning} from './helpers/detectVariableMacroIntersections';

export function QueryEditor(props: QueryEditorProps<CHDataSource, CHQuery, CHDataSourceOptions>): any {
  const { datasource, query, onChange, onRunQuery, data } = props;
  const isAnnotationView = !props.app;
  const initializedQuery = initializeQueryDefaults(query, isAnnotationView, datasource, onChange);



  const [formattedData, error] = useFormattedData(initializedQuery, datasource, data?.request);
  const { data: autocompleteData, hasPermissionError } = useAutocompleteData(datasource);

  useEffect(() => {
    // Compare with the stored formatted text, not with the raw query: interpolation
    // always prepends the dashboard comment, so a raw query never equals the
    // interpolated one and this effect would push a new query on every pass.
    if (formattedData !== initializedQuery.formattedQuery) {
      onChange({ ...initializedQuery, formattedQuery: formattedData })
    }

    // eslint-disable-next-line
  }, [formattedData, initializedQuery.query, initializedQuery.formattedQuery]);

  const [editorMode, setEditorMode] = useState(initializedQuery.editorMode || EditorMode.Builder);
  useQueryState(query, onChange, datasource);

  // Everything the editor shows is derived from the query now, so each emission has to be
  // measured against the newest query, not the one this closure happened to capture.
  const latestQuery = useRef(initializedQuery);
  latestQuery.current = initializedQuery;

  const onSqlChange = (sql: string) => {
    // Push the text even when it looks unchanged: Monaco re-seats its model from the value
    // prop, and only a push moves the stored text forward. Read the newest query, because
    // this callback may come from a render that predates a field toggle.
    onChange({ ...latestQuery.current, query: sql });
  };
  const onFieldChange = (field: any) => onChange({ ...latestQuery.current, [field.fieldName]: field.value });
  const onTriggerQuery = () => onRunQuery();

  // @ts-ignore
  const adHocFilters = getAdhocFilters(datasource?.name, query.datasource?.uid);
  // @ts-ignore
  const adHocFiltersKey = adHocFilters.map(({ key, operator, value }) => `${key}${operator}${value}`).join(',');
  const areAdHocFiltersAvailable = !!adHocFilters.length;

  // Detect variable/macro name conflicts
  const variableMacroConflicts = detectVariableMacroIntersections();
  const conflictWarning = createVariableMacroConflictWarning(variableMacroConflicts);

  useEffect(() => {
    if (props.app !== CoreApp.Explore) {
      onChange({ ...initializedQuery, adHocFilters: adHocFilters });
    }

    // eslint-disable-next-line
  }, [props.app, adHocFiltersKey]);

  return (
    <>
      <QueryHeader
        query={initializedQuery}
        datasource={datasource}
        editorMode={editorMode}
        setEditorMode={setEditorMode}
        isAnnotationView={isAnnotationView}
        onTriggerQuery={onTriggerQuery}
        onChange={onChange}
        hasAutocompleteError={hasPermissionError}
      />
      {error ? <Alert title={error} elevated style={{ marginTop: '5px', marginBottom: '5px' }} /> : null}
      {conflictWarning ? (
        <Alert 
          title="Variable/Macro Name Conflict Warning" 
          severity="warning" 
          elevated 
          style={{ marginTop: '5px', marginBottom: '5px' }}
        >
          {conflictWarning}
        </Alert>
      ) : null}
      {editorMode === EditorMode.Builder && (
        <QueryBuilder
          query={initializedQuery}
          datasource={datasource}
          onChange={(items: CHQuery) => onChange({ ...items })}
          onRunQuery={onTriggerQuery}
        />
      )}
      {editorMode === EditorMode.SQL && (
        <QueryTextEditor
          adhocFilters={initializedQuery.adHocFilters}
          areAdHocFiltersAvailable={areAdHocFiltersAvailable}
          query={initializedQuery}
          onSqlChange={onSqlChange}
          onRunQuery={onTriggerQuery}
          onFieldChange={onFieldChange}
          formattedData={formattedData}
          datasource={datasource}
          isAnnotationView={isAnnotationView}
          autocompleteData={autocompleteData}
        />
      )}
    </>
  );
}

export function QueryEditorVariable(props: QueryEditorProps<CHDataSource, CHQuery, CHDataSourceOptions>): any {

  const { datasource, query, onChange, onRunQuery } = props;
  let processedQuery
  if (typeof props.query as string | CHQuery === 'string') {
    processedQuery = {query: query, datasourceMode: DatasourceMode.Variable }
  } else {
    processedQuery = query
  };

  const isAnnotationView = false
  const initializedQuery = initializeQueryDefaultsForVariables(processedQuery, isAnnotationView, datasource, onChange);
  // the variable editor has no dashboard time range, tell the hook so it can
  // interpolate instead of showing the raw query (see useFormattedData)
  const [formattedData, error] = useFormattedData(initializedQuery, datasource, undefined, true);
  const [editorMode, setEditorMode] = useState(initializedQuery.editorMode || EditorMode.Builder);

  useEffect(() => {
    // Compare with the stored formatted text, not with the raw query: interpolation
    // always prepends the dashboard comment, so a raw query never equals the
    // interpolated one and this effect would push a new query on every pass.
    if (formattedData !== initializedQuery.formattedQuery) {
      onChange({ ...initializedQuery, formattedQuery: formattedData })
    }

    // eslint-disable-next-line
  }, [formattedData, initializedQuery.query, initializedQuery.formattedQuery]);

  useQueryState(query, onChange, datasource);
  // Everything the editor shows is derived from the query now, so each emission has to be
  // measured against the newest query, not the one this closure happened to capture.
  const latestQuery = useRef(initializedQuery);
  latestQuery.current = initializedQuery;

  const onSqlChange = (sql: string) => {
    // Push the text even when it looks unchanged: Monaco re-seats its model from the value
    // prop, and only a push moves the stored text forward. Read the newest query, because
    // this callback may come from a render that predates a field toggle.
    onChange({ ...latestQuery.current, query: sql });
  };
  const onFieldChange = (field: any) => onChange({ ...latestQuery.current, [field.fieldName]: field.value });
  const onTriggerQuery = () => onRunQuery();

  // @ts-ignore
  const adHocFilters = getAdhocFilters(datasource?.name, query.datasource?.uid);
  // @ts-ignore
  const adHocFiltersKey = adHocFilters.map(({ key, operator, value }) => `${key}${operator}${value}`).join(',');
  const areAdHocFiltersAvailable = !!adHocFilters.length;

  // Detect variable/macro name conflicts
  const variableMacroConflicts = detectVariableMacroIntersections();
  const conflictWarning = createVariableMacroConflictWarning(variableMacroConflicts);

  useEffect(() => {
    if (props.app !== CoreApp.Explore) {
      onChange({ ...initializedQuery, adHocFilters: adHocFilters });
    }
    // eslint-disable-next-line
  }, [props.app, adHocFiltersKey]);

  return (
    <>
      <QueryHeader
        query={initializedQuery}
        datasource={datasource}
        editorMode={editorMode}
        setEditorMode={setEditorMode}
        isAnnotationView={isAnnotationView}
        onTriggerQuery={onTriggerQuery}
        onChange={onChange}
        hasAutocompleteError={false}
      />
      {error ? <Alert title={error} elevated style={{ marginTop: '5px', marginBottom: '5px' }} /> : null}
      {conflictWarning ? (
        <Alert 
          title="Variable/Macro Name Conflict Warning" 
          severity="warning" 
          elevated 
          style={{ marginTop: '5px', marginBottom: '5px' }}
        >
          {conflictWarning}
        </Alert>
      ) : null}
      {editorMode === EditorMode.Builder && (
        <QueryBuilder
          query={initializedQuery}
          datasource={datasource}
          onChange={(items: CHQuery) => onChange({ ...items })}
          onRunQuery={onTriggerQuery}
        />
      )}
      {editorMode === EditorMode.SQL && (
        <QueryTextEditor
          adhocFilters={initializedQuery.adHocFilters}
          areAdHocFiltersAvailable={areAdHocFiltersAvailable}
          query={initializedQuery}
          onSqlChange={onSqlChange}
          onRunQuery={onTriggerQuery}
          onFieldChange={onFieldChange}
          formattedData={formattedData}
          datasource={datasource}
          isAnnotationView={isAnnotationView}
        />
      )}
    </>
  );
}

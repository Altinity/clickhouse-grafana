import React, { useEffect, useState } from 'react';
import { initiateEditor, LANGUAGE_ID, THEME_NAME } from './editor/initiateEditor';
import { CodeEditor } from '@grafana/ui';
import { useSystemDatabases } from '../../hooks/useSystemDatabases';
import { MONACO_EDITOR_OPTIONS } from '../../../constants';
import { DatasourceMode } from '../../../../types/types';

export const SQLCodeEditor = ({ query, onSqlChange, onRunQuery, datasource, autocompleteData }: any) => {
  const [initialized, setInitialized] = useState(false);
  const databasesData = useSystemDatabases(datasource);
  // The panel query is the only source of truth for the editor text: a local copy
  // always lags one render behind the Monaco model, and the Grafana >= 13.4 editor
  // re-seats the model from the value prop whenever the two disagree, so text was
  // undone as fast as it was typed - until React dropped the page with error #185.
  const sqlText = query.query ?? '';

  useEffect(() => {
    // Push the stored text once so the panel state and the editor agree.
    if (query.datasourceMode !== DatasourceMode.Variable) {
      onSqlChange(sqlText);
    }

    // eslint-disable-next-line
  }, []);

  useEffect(() => {
    if (!autocompleteData || !databasesData || !initialized) {
      return;
    }

    // eslint-disable-next-line react-hooks/set-state-in-effect
    setInitialized(false);

    // @ts-ignore
    initiateEditor(
      datasource.templateSrv.getVariables().map((item) => `${item.name}`),
      // @ts-ignore
      window.monaco,
      autocompleteData,
      databasesData
    );
    setTimeout(() => {
      // @ts-ignore
      window.monaco.editor.setTheme(THEME_NAME);
    }, 20);
  }, [autocompleteData, databasesData, initialized, datasource.templateSrv]);

  // Only run query on blur for non-variable mode
  const handleBlur = (updatedQuery) => {
    if (query.datasourceMode === DatasourceMode.Variable) {
      onSqlChange(updatedQuery);
    } else {
      onRunQuery(updatedQuery);
    }
  };

  return (
    <div style={{ position: 'relative', width: '100%', marginTop: '10px' }}>
      <CodeEditor
        height={Math.max(sqlText.split('\n').length * 18, 150)}
        value={sqlText}
        language={LANGUAGE_ID}
        monacoOptions={MONACO_EDITOR_OPTIONS}
        onBeforeEditorMount={() => setInitialized(true)}
        onChange={onSqlChange}
        onBlur={handleBlur}
      />
    </div>
  );
};

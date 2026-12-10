import { CHQuery } from '../../../types/types';
import { CHDataSource } from '../../../datasource/datasource';
import { useSystemDatabases } from './useSystemDatabases';
import { useAutocompleteData } from './useAutocompletionData';
import { useEffect, useState } from 'react';

// The variable editor has no dashboard time range, but datasource.replace()
// dereferences options.range.from/to, so without a range the query is never
// interpolated and the generated SQL stays raw. Fall back to Grafana's default
// picker window, which is what a dashboard without an explicit range uses.
const variableEditorRange = () => ({
  from: new Date(Date.now() - 6 * 60 * 60 * 1000),
  to: new Date(),
});

// Only the range of a request matters for interpolation, and the request object is
// rebuilt on every render, so it is reduced to primitives for the effect deps.
const rangeValueOf = (source: any): string => {
  const stamp = (value: any) =>
    typeof value?.valueOf === 'function' ? String(value.valueOf()) : String(value ?? '');
  return stamp(source?.range?.from) + '>' + stamp(source?.range?.to);
};

export const useFormattedData = (
  query: CHQuery,
  datasource: CHDataSource,
  options?: any,
  isVariableEditor = false
): [string, string | null] => {
  useSystemDatabases(datasource);
  useAutocompleteData(datasource);
  const [formattedData, setFormattedData] = useState(query.query);
  const [error, setError] = useState<string | null>(null);

  // The query prop is rebuilt on every render, so depending on its identity re-ran
  // this effect - and with it a backend round trip - after every single render.
  const { formattedQuery: _storedFormattedQuery, ...interpolatedFields } = query;
  const queryKey = JSON.stringify(interpolatedFields);
  const rangeKey = [rangeValueOf(datasource.options), rangeValueOf(options)].join('~');

  useEffect(() => {
    // Determine if we're in a context where template replacement is possible
    const hasExecutionContext = datasource.options?.range || options?.range || isVariableEditor;
    const hasTemplateService = !!datasource.templateSrv;

    // replace() is a backend round trip and this effect fires on every query
    // change, so several requests can be in flight at once and resolve out of
    // order. Only the result of the latest request may reach the state,
    // otherwise the generated SQL shows a stale query object.
    let stale = false;

    if (hasExecutionContext && hasTemplateService) {
      // Prefer the options that actually carry a range: the datasource keeps
      // its own options object, and in the variable editor neither of them has
      // a range yet. Never mutate the datasource options in place.
      const source = datasource.options?.range
        ? datasource.options
        : options?.range
          ? options
          : datasource.options || options || {};
      const request = source.range ? source : { ...source, range: variableEditorRange() };

      // Normal dashboard mode - perform replacement
      datasource.replace(request, query).then((replaced) => {
        if (stale) {
          return;
        }
        setFormattedData(replaced.stmt);
        setError(null);
      }).catch((e) => {
        if (stale) {
          return;
        }
        setFormattedData(query.query);
        const errorStr = e.data?.error || e.toString();
        setError(errorStr);
      });
    } else if (hasTemplateService) {
      // Alerts/Explore mode - no execution context yet
      // This is EXPECTED behavior, not an error
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setFormattedData(query.query);
      setError(null);
    } else {
      // Critical error - no template service available
      setFormattedData(query.query);
      setError('Grafana template service unavailable. Please refresh the page.');
    }

    return () => {
      stale = true;
    };
    // eslint-disable-next-line
  }, [queryKey, rangeKey, datasource.name, datasource.options, datasource.templateSrv, isVariableEditor]);

  return [formattedData, error];
};

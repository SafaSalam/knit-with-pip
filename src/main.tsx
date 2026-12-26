import { render } from 'preact';
import '@fontsource/jersey-15/latin-400.css';
import './styles.css';
import { App } from './app';
import { preload } from './art';

preload();
render(<App />, document.getElementById('app')!);

/**
 * Applies to CLI commands (studio, render). When using the Node.js APIs,
 * pass options directly instead. All options: https://remotion.dev/docs/config
 */
import { Config } from '@remotion/cli/config';

Config.setRspack(true);
Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);

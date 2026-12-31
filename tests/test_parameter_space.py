"""Regression tests for two-metric trade-off analysis."""

import unittest

import numpy as np
import pandas as pd

from analysis.thermodynamics import ParameterSpaceAnalyzer


class TradeoffTests(unittest.TestCase):
    def setUp(self):
        self.analyzer = ParameterSpaceAnalyzer()

    def test_tied_optima_and_dominance_in_one_metric(self):
        front = self.analyzer._find_pareto_frontier(
            np.array([1, 1, 2, 1]), np.array([1, 1, 1, 2])
        )
        np.testing.assert_array_equal(front, [0, 1])

    def test_incomplete_pairs_preserve_original_positions(self):
        data = pd.DataFrame(
            {'a': [1, np.nan, 2, 0, 3], 'b': [3, 0, 2, np.nan, 1]},
            index=[11, 13, 15, 17, 19]
        )
        result = self.analyzer.analyze_tradeoffs(data, 'a', 'b')
        np.testing.assert_array_equal(result['pareto_frontier'], [0, 2, 4])
        self.assertAlmostEqual(result['correlation'], -1)
        self.assertAlmostEqual(result['tradeoff_strength'], 1)

    def test_positive_correlation_is_not_a_tradeoff(self):
        data = pd.DataFrame({'a': [1, 2, 3], 'b': [1, 2, 3]})
        result = self.analyzer.analyze_tradeoffs(data, 'a', 'b')
        self.assertAlmostEqual(result['correlation'], 1)
        self.assertEqual(result['tradeoff_strength'], 0)

    def test_undefined_correlation(self):
        for values, expected in [([np.nan, np.nan], []),
                                 ([np.nan, 1], [1]), ([1, 1], [0])]:
            with self.subTest(values=values):
                data = pd.DataFrame({'a': values, 'b': [1, 2]})
                result = self.analyzer.analyze_tradeoffs(data, 'a', 'b')
                front = result['pareto_frontier']
                self.assertTrue(np.issubdtype(front.dtype, np.integer))
                np.testing.assert_array_equal(front, expected)
                self.assertTrue(np.isnan(result['correlation']))
                self.assertTrue(np.isnan(result['tradeoff_strength']))

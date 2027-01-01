window.EGOQA_DATA = {
 "headline": {
  "clips_evaluated": 6,
  "accepted": 3,
  "accept_rate": 0.5,
  "mean_weighted_score": 85.64,
  "clips_with_first_error": 3
 },
 "kappa": {
  "items": 40,
  "observed_agreement": 0.775,
  "expected_agreement": 0.4094,
  "kappa": 0.619,
  "interpretation": "substantial",
  "disagreements": [
   {
    "rater_a": "reject",
    "rater_b": "accept",
    "count": 3
   },
   {
    "rater_a": "reject",
    "rater_b": "review",
    "count": 2
   },
   {
    "rater_a": "accept",
    "rater_b": "review",
    "count": 1
   },
   {
    "rater_a": "review",
    "rater_b": "accept",
    "count": 1
   },
   {
    "rater_a": "review",
    "rater_b": "reject",
    "count": 1
   },
   {
    "rater_a": "accept",
    "rater_b": "reject",
    "count": 1
   }
  ]
 },
 "qa": {
  "clips": 6,
  "flags_by_type": {
   "privacy_leakage": 3,
   "occlusion": 15
  },
  "flags_by_severity": {
   "high": 3,
   "low": 15
  },
  "clips_without_high_flags": 3,
  "clean_rate": 0.5
 },
 "clips": [
  {
   "clip_id": "fold_clothes_A",
   "task": "fold_clothes",
   "duration_s": 60.0,
   "coverage": 1.0,
   "hand_visibility": {
    "left": 0.9333,
    "right": 1.0,
    "both": 0.9333
   },
   "rubric": {
    "physical_plausibility": 4.56,
    "temporal_consistency": 4.47,
    "hand_object_contact": 4.8,
    "occlusion_handling": 5.0,
    "privacy_safety": 5.0,
    "justification": "Auto-baseline from 30 sampled frames: mean physical-error 0.09, both-hands visibility 93%, segment coverage 100%, privacy-hit frames 0.",
    "weighted_total": 94.44,
    "verdict": "accept",
    "weakest_dimension": "temporal_consistency"
   },
   "first_visible_error": null,
   "segments": [
    {
     "start_s": 0.0,
     "end_s": 12.0,
     "action": "pick garment",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 12.0,
     "end_s": 24.0,
     "action": "shake out",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 24.0,
     "end_s": 36.0,
     "action": "fold sleeves",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 36.0,
     "end_s": 48.0,
     "action": "fold in half",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 48.0,
     "end_s": 60.0,
     "action": "place in drawer",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    }
   ],
   "qa_flag_count": 0,
   "qa_types": []
  },
  {
   "clip_id": "fold_clothes_B",
   "task": "fold_clothes",
   "duration_s": 60.0,
   "coverage": 1.0,
   "hand_visibility": {
    "left": 1.0,
    "right": 1.0,
    "both": 1.0
   },
   "rubric": {
    "physical_plausibility": 3.04,
    "temporal_consistency": 4.21,
    "hand_object_contact": 5.0,
    "occlusion_handling": 4.79,
    "privacy_safety": 2.5,
    "justification": "Auto-baseline from 30 sampled frames: mean physical-error 0.39, both-hands visibility 100%, segment coverage 100%, privacy-hit frames 1.",
    "weighted_total": 76.95,
    "verdict": "review",
    "weakest_dimension": "privacy_safety"
   },
   "first_visible_error": {
    "timestamp_s": 40.0,
    "confirmed_at_s": 42.0,
    "error_score": 0.68,
    "note": "object floats above hand / interpenetration"
   },
   "segments": [
    {
     "start_s": 0.0,
     "end_s": 12.0,
     "action": "pick garment",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 12.0,
     "end_s": 24.0,
     "action": "shake out",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 24.0,
     "end_s": 36.0,
     "action": "fold sleeves",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 36.0,
     "end_s": 48.0,
     "action": "fold in half",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 48.0,
     "end_s": 60.0,
     "action": "place in drawer",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    }
   ],
   "qa_flag_count": 6,
   "qa_types": [
    "occlusion",
    "privacy_leakage"
   ]
  },
  {
   "clip_id": "set_table_A",
   "task": "set_table",
   "duration_s": 60.0,
   "coverage": 1.0,
   "hand_visibility": {
    "left": 0.9333,
    "right": 1.0,
    "both": 0.9333
   },
   "rubric": {
    "physical_plausibility": 4.58,
    "temporal_consistency": 4.47,
    "hand_object_contact": 4.8,
    "occlusion_handling": 5.0,
    "privacy_safety": 5.0,
    "justification": "Auto-baseline from 30 sampled frames: mean physical-error 0.09, both-hands visibility 93%, segment coverage 100%, privacy-hit frames 0.",
    "weighted_total": 94.56,
    "verdict": "accept",
    "weakest_dimension": "temporal_consistency"
   },
   "first_visible_error": null,
   "segments": [
    {
     "start_s": 0.0,
     "end_s": 12.0,
     "action": "place plates",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 12.0,
     "end_s": 24.0,
     "action": "place glasses",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 24.0,
     "end_s": 36.0,
     "action": "lay cutlery",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 36.0,
     "end_s": 48.0,
     "action": "fold napkins",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 48.0,
     "end_s": 60.0,
     "action": "final check",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    }
   ],
   "qa_flag_count": 0,
   "qa_types": []
  },
  {
   "clip_id": "set_table_B",
   "task": "set_table",
   "duration_s": 60.0,
   "coverage": 1.0,
   "hand_visibility": {
    "left": 1.0,
    "right": 1.0,
    "both": 1.0
   },
   "rubric": {
    "physical_plausibility": 3.06,
    "temporal_consistency": 4.13,
    "hand_object_contact": 5.0,
    "occlusion_handling": 4.79,
    "privacy_safety": 2.5,
    "justification": "Auto-baseline from 30 sampled frames: mean physical-error 0.39, both-hands visibility 100%, segment coverage 100%, privacy-hit frames 1.",
    "weighted_total": 76.75,
    "verdict": "review",
    "weakest_dimension": "privacy_safety"
   },
   "first_visible_error": {
    "timestamp_s": 40.0,
    "confirmed_at_s": 42.0,
    "error_score": 0.66,
    "note": "object floats above hand / interpenetration"
   },
   "segments": [
    {
     "start_s": 0.0,
     "end_s": 12.0,
     "action": "place plates",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 12.0,
     "end_s": 24.0,
     "action": "place glasses",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 24.0,
     "end_s": 36.0,
     "action": "lay cutlery",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 36.0,
     "end_s": 48.0,
     "action": "fold napkins",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 48.0,
     "end_s": 60.0,
     "action": "final check",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    }
   ],
   "qa_flag_count": 6,
   "qa_types": [
    "occlusion",
    "privacy_leakage"
   ]
  },
  {
   "clip_id": "tidy_room_A",
   "task": "tidy_room",
   "duration_s": 60.0,
   "coverage": 1.0,
   "hand_visibility": {
    "left": 0.9333,
    "right": 1.0,
    "both": 0.9333
   },
   "rubric": {
    "physical_plausibility": 4.59,
    "temporal_consistency": 4.53,
    "hand_object_contact": 4.8,
    "occlusion_handling": 5.0,
    "privacy_safety": 5.0,
    "justification": "Auto-baseline from 30 sampled frames: mean physical-error 0.08, both-hands visibility 93%, segment coverage 100%, privacy-hit frames 0.",
    "weighted_total": 94.86,
    "verdict": "accept",
    "weakest_dimension": "temporal_consistency"
   },
   "first_visible_error": null,
   "segments": [
    {
     "start_s": 0.0,
     "end_s": 12.0,
     "action": "pick up items",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 12.0,
     "end_s": 24.0,
     "action": "return to shelf",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 24.0,
     "end_s": 36.0,
     "action": "straighten surface",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 36.0,
     "end_s": 48.0,
     "action": "wipe surface",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    },
    {
     "start_s": 48.0,
     "end_s": 60.0,
     "action": "final check",
     "annotator": "annotator-1",
     "quality": "good",
     "duration_s": 12.0
    }
   ],
   "qa_flag_count": 0,
   "qa_types": []
  },
  {
   "clip_id": "tidy_room_B",
   "task": "tidy_room",
   "duration_s": 60.0,
   "coverage": 1.0,
   "hand_visibility": {
    "left": 1.0,
    "right": 1.0,
    "both": 1.0
   },
   "rubric": {
    "physical_plausibility": 2.97,
    "temporal_consistency": 4.15,
    "hand_object_contact": 5.0,
    "occlusion_handling": 4.79,
    "privacy_safety": 2.5,
    "justification": "Auto-baseline from 30 sampled frames: mean physical-error 0.41, both-hands visibility 100%, segment coverage 100%, privacy-hit frames 1.",
    "weighted_total": 76.29,
    "verdict": "review",
    "weakest_dimension": "privacy_safety"
   },
   "first_visible_error": {
    "timestamp_s": 42.0,
    "confirmed_at_s": 44.0,
    "error_score": 0.7,
    "note": "object floats above hand / interpenetration"
   },
   "segments": [
    {
     "start_s": 0.0,
     "end_s": 12.0,
     "action": "pick up items",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 12.0,
     "end_s": 24.0,
     "action": "return to shelf",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 24.0,
     "end_s": 36.0,
     "action": "straighten surface",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 36.0,
     "end_s": 48.0,
     "action": "wipe surface",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    },
    {
     "start_s": 48.0,
     "end_s": 60.0,
     "action": "final check",
     "annotator": "annotator-1",
     "quality": "usable",
     "duration_s": 12.0
    }
   ],
   "qa_flag_count": 6,
   "qa_types": [
    "occlusion",
    "privacy_leakage"
   ]
  }
 ],
 "pairs": [
  {
   "clip_a": "fold_clothes_A",
   "clip_b": "fold_clothes_B",
   "total_a": 94.44,
   "total_b": 76.95,
   "margin": 17.49,
   "winner": "A",
   "reason": "A wins mainly on privacy safety (+2.5).",
   "dimension_deltas_a_minus_b": {
    "physical_plausibility": 1.52,
    "temporal_consistency": 0.26,
    "hand_object_contact": -0.2,
    "occlusion_handling": 0.21,
    "privacy_safety": 2.5
   },
   "first_error_a": null,
   "first_error_b": {
    "timestamp_s": 40.0,
    "confirmed_at_s": 42.0,
    "error_score": 0.68,
    "note": "object floats above hand / interpenetration"
   }
  },
  {
   "clip_a": "set_table_A",
   "clip_b": "set_table_B",
   "total_a": 94.56,
   "total_b": 76.75,
   "margin": 17.81,
   "winner": "A",
   "reason": "A wins mainly on privacy safety (+2.5).",
   "dimension_deltas_a_minus_b": {
    "physical_plausibility": 1.52,
    "temporal_consistency": 0.34,
    "hand_object_contact": -0.2,
    "occlusion_handling": 0.21,
    "privacy_safety": 2.5
   },
   "first_error_a": null,
   "first_error_b": {
    "timestamp_s": 40.0,
    "confirmed_at_s": 42.0,
    "error_score": 0.66,
    "note": "object floats above hand / interpenetration"
   }
  },
  {
   "clip_a": "tidy_room_A",
   "clip_b": "tidy_room_B",
   "total_a": 94.86,
   "total_b": 76.29,
   "margin": 18.57,
   "winner": "A",
   "reason": "A wins mainly on privacy safety (+2.5).",
   "dimension_deltas_a_minus_b": {
    "physical_plausibility": 1.62,
    "temporal_consistency": 0.38,
    "hand_object_contact": -0.2,
    "occlusion_handling": 0.21,
    "privacy_safety": 2.5
   },
   "first_error_a": null,
   "first_error_b": {
    "timestamp_s": 42.0,
    "confirmed_at_s": 44.0,
    "error_score": 0.7,
    "note": "object floats above hand / interpenetration"
   }
  }
 ]
};

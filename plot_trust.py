from telephone_game import load_trust_scores, plot_trust_scores

trust_scores = load_trust_scores("trust_scores.txt")
plot_trust_scores(trust_scores, save_path="average_trust_score.png")
print("Plot saved to average_trust_score.png")

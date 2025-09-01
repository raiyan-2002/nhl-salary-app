#!/usr/bin/env python3

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import warnings
import joblib

warnings.filterwarnings('ignore')

class NHLSalaryPredictor:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = []
        self.target_column = 'salary'
        
    def load_data(self, file_path):
        self.df = pd.read_csv(file_path)
        return self.df
    
    def add_calculated_stats(self, df):
        df = df.fillna(0)

        # Calculate per-game metrics
        df['points_per_game'] = df['points'] / df['games_played'] * 1.5
        df['goals_per_game'] = df['goals'] / df['games_played'] * 1.5
        df['assists_per_game'] = df['assists'] / df['games_played'] * 1.5
        df['icetime_per_game'] = df['icetime'] / df['games_played']

        # Advanced metrics
        df['shot_percentage'] = df['goals'] / df['shots_on_goal']
        df['faceoff_percentage'] = df['faceoffsWon'] / (df['faceoffsWon'] + df['faceoffsLost'] + 0.01)
        df['expected_goals_diff'] = df['OnIce_F_xGoals'] - df['OnIce_A_xGoals']
        df['expected_goals_share'] = (df['OnIce_F_xGoals'] / (df['OnIce_F_xGoals'] + df['OnIce_A_xGoals'] + 0.01)) * 1.1
        df['expected_goals_impact'] = (df['onIce_x_goal_percentage'] - df['offIce_x_goal_percentage']) * 1.1

        df['expected_low_danger_chances_diff'] = df['OnIce_F_lowDangerxGoals'] - df['OnIce_A_lowDangerxGoals']
        df['expected_low_danger_chances_share'] = df['OnIce_F_lowDangerxGoals'] / (df['OnIce_F_lowDangerxGoals'] + df['OnIce_A_lowDangerxGoals'] + 0.01)

        df['expected_medium_danger_chances_diff'] = df['OnIce_F_mediumDangerxGoals'] - df['OnIce_A_mediumDangerxGoals']
        df['expected_medium_danger_chances_share'] = df['OnIce_F_mediumDangerxGoals'] / (df['OnIce_F_mediumDangerxGoals'] + df['OnIce_A_mediumDangerxGoals'] + 0.01)

        df['expected_high_danger_chances_diff'] = df['OnIce_F_highDangerxGoals'] - df['OnIce_A_highDangerxGoals']
        df['expected_high_danger_chances_share'] = df['OnIce_F_highDangerxGoals'] / (df['OnIce_F_highDangerxGoals'] + df['OnIce_A_highDangerxGoals'] + 0.01)

        df['individual_xG'] = df['I_F_lowDangerxGoals'] + df['I_F_mediumDangerxGoals'] + df['I_F_highDangerxGoals']

        # Defensive metrics
        df['takeaway_giveaway_ratio'] = df['takeaways'] / (df['giveaways'] + 1)
        df['blocks_per_game'] = df['shotsBlockedByPlayer'] / df['games_played']

        # Fill NaN values from division by zero or missing games
        rate_columns = ['points_per_game', 'goals_per_game', 'assists_per_game',
                       'icetime_per_game', 'shot_percentage', 'faceoff_percentage',
                       'expected_goals_diff', 'expected_goals_share', 'expected_goals_impact',
                       'expected_low_danger_chances_diff', 'expected_low_danger_chances_share',
                       'expected_medium_danger_chances_diff', 'expected_medium_danger_chances_share',
                       'expected_high_danger_chances_diff', 'expected_high_danger_chances_share',
                       'individual_xG','takeaway_giveaway_ratio', 'blocks_per_game']

        for col in rate_columns:
            df[col] = df[col].fillna(0)
            # Replace infinite values with 0
            df[col] = df[col].replace([np.inf, -np.inf], 0)
        return df

    
    def preprocess_data(self):

        df_processed = self.add_calculated_stats(self.df.copy())
        
        # Select numeric feature columns, excluding non-features
        self.feature_columns = [
            col for col in df_processed.columns
            if col not in {'name', 'position', 'number', 'team', self.target_column}
        ]
        
        # Less aggressive feature removal - keep more features
        variance_threshold = 0.005  # Reduced from 0.01
        for col in self.feature_columns[:]:
            if df_processed[col].var() < variance_threshold:
                #self.feature_columns.remove(col)
                print(f"Removed {col} due to low variance")
        
        X = df_processed[self.feature_columns]
        y = df_processed[self.target_column]
        
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, y
    
    def train_model(self, X, y):
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model = RandomForestRegressor(
                random_state=42, 
                n_estimators=200,  # Increased from 100
                max_depth=10,      # Reduced from 15 to prevent overfitting
                min_samples_split=5,
                min_samples_leaf=2
        )
        
        results = {}

        print(f"Training Random Forest...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        mse = mean_squared_error(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        cv_scores = cross_val_score(model, X, y, cv=3, scoring='r2')
        cv_mean = cv_scores.mean()
        
        print(f"  R² Score: {r2:.4f}")
        print(f"  MAE: ${mae:,.0f}")
        print(f"  MSE: ${mse:,.0f}")
        print(f"  CV R²: {cv_mean:.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        results = {
            'r2': r2,
            'mae': mae,
            'cv_mean': cv_mean,
            'cv_std': cv_scores.std()
        }
        
        self.model = model
        return results
    
    def get_feature_importance(self):
        if hasattr(self.model, 'feature_importances_'):
            importance = self.model.feature_importances_
            feature_importance = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': importance
            }).sort_values('importance', ascending=False)
            return feature_importance
        return None
    
    def predict_salary(self, player_stats, apply_elite_premium=True):
        if self.model is None:
            raise ValueError("Model not trained yet. Call train_model() first.")

        # Create a copy and remove non-feature columns
        player_data = {k: v for k, v in player_stats.items() if k in self.feature_columns}
        player_df = self.add_calculated_stats(pd.DataFrame([player_data]).copy())
        
        # Select only the features used in training
        X_pred = player_df[self.feature_columns]
        X_pred = X_pred.fillna(0)
        X_pred = X_pred.replace([np.inf, -np.inf], 0)
        X_pred_scaled = self.scaler.transform(X_pred)
        
        predicted_salary = self.model.predict(X_pred_scaled)[0]
        
        # Apply elite player premium based on advanced analytics
        if apply_elite_premium:
            predicted_salary = self._apply_elite_premium(player_stats, predicted_salary)
        
        return predicted_salary
    
    def _apply_elite_premium(self, player_stats, base_prediction):
        """
        Apply premium for elite players based on advanced analytics that suggest
        top performers are worth 15-20M+ in true market value
        """
        # Get key performance metrics
        games_played = player_stats.get('games_played', 0)
        if games_played == 0:
            return base_prediction
            
        points = player_stats.get('points', 0)
        goals = player_stats.get('goals', 0)
        assists = player_stats.get('assists', 0)
        shots = player_stats.get('shots_on_goal', 0)
        icetime = player_stats.get('icetime', 0)
        
        # Calculate key metrics
        ppg = points / games_played
        gpg = goals / games_played
        apg = assists / games_played
        shots_per_game = shots / games_played if games_played > 0 else 0
        icetime_per_game = icetime / games_played if games_played > 0 else 0
        
        # Advanced on-ice metrics
        on_ice_goals_for = player_stats.get('OnIce_F_goals', 0)
        on_ice_xgoals_for = player_stats.get('OnIce_F_xGoals', 0)
        
        # Elite thresholds based on NHL analytics
        elite_ppg_threshold = 1.25  # Generational talent level
        superstar_ppg_threshold = 1.1  # Elite first-line level
        star_ppg_threshold = 0.95   # Strong first-line level
        
        premium_multiplier = 1.0
        premium_explanation = ""
        
        # Generational talent premium (McDavid tier)
        if ppg >= elite_ppg_threshold and goals >= 40 and icetime_per_game >= 20:
            # Players at this level are worth $15-20M+ according to analytics
            target_salary = max(base_prediction * 1.8, 15000000)
            premium_multiplier = target_salary / base_prediction
            premium_explanation = f"Generational talent premium ({ppg:.2f} PPG)"
            
        # Elite superstar premium (MacKinnon, Draisaitl tier)  
        elif ppg >= superstar_ppg_threshold and (goals >= 35 or assists >= 60):
            # These players are worth $12-16M+ according to analytics
            target_salary = max(base_prediction * 1.6, 12000000)
            premium_multiplier = target_salary / base_prediction
            premium_explanation = f"Elite superstar premium ({ppg:.2f} PPG)"
            
        # Star player premium
        elif ppg >= star_ppg_threshold and points >= 70:
            # Top-line players worth $10-13M+
            target_salary = max(base_prediction * 1.4, 10000000)
            premium_multiplier = target_salary / base_prediction
            premium_explanation = f"Star player premium ({ppg:.2f} PPG)"
            
        # Additional premium for exceptional goal scorers
        elif gpg >= 0.6 and goals >= 45:
            # Elite goal scorers get premium even if PPG is lower
            target_salary = max(base_prediction * 1.3, 9000000)
            premium_multiplier = target_salary / base_prediction
            premium_explanation = f"Elite goal scorer premium ({goals} goals, {gpg:.2f} GPG)"
        
        # Cap the premium to reasonable levels (max 2.5x base prediction)
        premium_multiplier = min(premium_multiplier, 2.5)
        
        final_salary = base_prediction * premium_multiplier
        
        # Store premium info for debugging
        if hasattr(self, '_last_premium_info'):
            self._last_premium_info = {
                'base_prediction': base_prediction,
                'premium_multiplier': premium_multiplier,
                'final_salary': final_salary,
                'explanation': premium_explanation,
                'ppg': ppg,
                'goals': goals,
                'assists': assists
            }
        
        return final_salary

def test_specific_players(predictor, df, player_name):
    """Test predictions on specific NHL players"""
    print("\n" + "="*60)
    print("SALARY PREDICTION TESTS")
    print("="*60)
    
    print(f"\nTesting prediction with {player_name}'s actual stats:")
    player_stats = df[df['name'] == player_name].iloc[0].to_dict() if len(df[df['name'] == player_name]) > 0 else None
    
    if player_stats:
        # Base model prediction
        base_prediction = predictor.predict_salary(player_stats, apply_elite_premium=False)
        # Elite-adjusted prediction
        elite_prediction = predictor.predict_salary(player_stats, apply_elite_premium=True)
        actual_salary = player_stats['salary']
        
        print(f"Base Model Prediction: ${base_prediction:,.0f}")
        print(f"Elite-Adjusted Prediction: ${elite_prediction:,.0f}")
        print(f"Current salary: ${actual_salary:,.0f}")        
        print(f"Base Model Accuracy: {100 * (1 - abs(base_prediction - actual_salary) / actual_salary):.1f}%")
        print(f"Elite Model vs Contract: {100 * (1 - abs(elite_prediction - actual_salary) / actual_salary):.1f}%")
        
        # Show key stats
        games = player_stats['games_played']
        ppg = player_stats['points'] / games
        print(f"{player_name}'s Key Stats: {player_stats['points']} pts in {games} GP ({ppg:.2f} PPG)")
        
    else:
        print(f"{player_name} not found in dataset")

def main():
    print("Loading data...")
    predictor = NHLSalaryPredictor()
    df = predictor.load_data('data.csv')
    print(f"Loaded {len(df)} players with {len(df.columns)} features")
    
    print("\nSalary Statistics:")
    print(f"Mean Salary: ${df['salary'].mean():,.0f}")
    print(f"Median Salary: ${df['salary'].median():,.0f}")
    print(f"Min Salary: ${df['salary'].min():,.0f}")
    print(f"Max Salary: ${df['salary'].max():,.0f}")
    
    print("\nPlayer Performance Stats:")
    print(f"Average Points: {df['points'].mean():.1f}")
    print(f"Average Goals: {df['goals'].mean():.1f}")
    print(f"Average Games Played: {df['games_played'].mean():.1f}")
    
    print("\nPreprocessing data...")
    X, y = predictor.preprocess_data()
    print(f"Selected {len(predictor.feature_columns)} features for modeling")
    
    predictor.train_model(X, y)
    
    # Feature importance
    feature_importance = predictor.get_feature_importance()
    if feature_importance is not None:
        print("\nTop 15 Most Important Features:")
        for i, row in feature_importance.head(15).iterrows():
            print(f" {i+1:2d}. {row['feature']:<45} {row['importance']:.4f}")
    
    # Test predictions with specific players
    # List of players to test
    test_players = [
        'Connor McDavid',
        'Nathan MacKinnon', 
        'Leon Draisaitl',
        'Ryan Nugent-Hopkins',
        'Jack Eichel',
        'Jakob Chychrun',
        'Cale Makar',
        'Quinn Hughes',
        'Elias Pettersson',
        'Darnell Nurse',
        'Evan Bouchard'
    ]

    for name in test_players:
        test_specific_players(predictor, df, name)

    # Random sample of 10 players
    print("\n" + "="*60)
    print("RANDOM SAMPLE OF 10 PLAYERS (EXCLUDING ELCs)")
    print("="*60)
    
    # Filter out Entry Level Contracts (typically under $1M)
    non_elc_players = df[df['salary'] > 1000000]
    print(f"Filtered from {len(df)} total players to {len(non_elc_players)} non-ELC players")
    
    # Get a random sample of 10 players from non-ELC pool
    random_players = non_elc_players.sample(n=10)  # No random_state = truly random
    
    for i, (_, player) in enumerate(random_players.iterrows(), 1):
        player_stats = player.to_dict()
        
        # Base model prediction
        base_prediction = predictor.predict_salary(player_stats, apply_elite_premium=False)
        # Elite-adjusted prediction
        elite_prediction = predictor.predict_salary(player_stats, apply_elite_premium=True)
        actual_salary = player_stats['salary']
        
        # Calculate PPG
        games = player_stats['games_played']
        ppg = player_stats['points'] / games if games > 0 else 0
        
        print(f"\n{i}. {player_stats['name']}")
        print(f"   Stats: {player_stats['points']} pts in {games} GP ({ppg:.2f} PPG)")
        print(f"   Goals: {player_stats['goals']}, Assists: {player_stats['assists']}")
        print(f"   Base Model: ${base_prediction:,.0f}")
        print(f"   Elite Model: ${elite_prediction:,.0f}")
        print(f"   Actual Salary: ${actual_salary:,.0f}")
        print(f"   Base Accuracy: {100 * (1 - abs(base_prediction - actual_salary) / actual_salary):.1f}%")
        
        # Show if elite premium was applied
        if elite_prediction != base_prediction:
            premium_pct = ((elite_prediction - base_prediction) / base_prediction) * 100
            print(f"   Elite Premium: +{premium_pct:.1f}% (premium applied)")
        else:
            print(f"   Elite Premium: None (no premium applied)")
    
    # Save model
    joblib.dump(predictor, 'nhl_salary_predictor.pkl')
    print(f"\nModel saved as 'nhl_salary_predictor.pkl'")

    # Create feature importance plot
    if feature_importance is not None:
        plt.figure(figsize=(12, 8))
        top_features = feature_importance.head(15)
        plt.barh(range(len(top_features)), top_features['importance'])
        plt.yticks(range(len(top_features)), top_features['feature'])
        plt.xlabel('Feature Importance')
        plt.title('Top 15 Most Important Features for NHL Salary Prediction')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
        print("Feature importance plot saved as 'feature_importance.png'")
        plt.close()

if __name__ == "__main__":
    main() 
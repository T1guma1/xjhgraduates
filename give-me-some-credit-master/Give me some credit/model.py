# -*- coding: utf-8 -*-
"""
Created on Tue Jun 12 10:58:44 2018

@author: daisydeng
"""

import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedShuffleSplit
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn import tree
from sklearn.pipeline import Pipeline
import joblib
from xgboost import XGBClassifier
import warnings
warnings.filterwarnings('ignore')
#RF模型：
#1.加载数据（训练和测试）和预处理数据
#2.将训练数据分解为training_new和test_new（用于验证模型）
#3.用Imputer处理数据：用Mean代替缺失值
#4.使用training_new数据建立RF模型：
#a 处理不平衡的数据分布
#b 使用带有CrossValidation的网格搜索执行参数调整
#c 输出最佳模型并对测试数据进行预测

#创建字典函数
#input: keys =[]and values=[]
#output: dict{}
def creatDictKV(keys, vals):
    lookup = {}
    if len(keys) == len(vals):
        for i in range(len(keys)):
            key = keys[i]
            val = vals[i]
            lookup[key] = val
    return lookup
#计算AUC函数
# input: y_true =[] and y_score=[]
# output: auc
def computeAUC(y_true,y_score):
    auc = roc_auc_score(y_true,y_score)
    print("auc=",auc)
    return auc


def build_pipeline(imputer: SimpleImputer, model) -> Pipeline:
    return Pipeline([('imputer', imputer), ('model', model)])

def main(save_model_path: str = 'model_pipeline.pkl'):
    # 路径
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, 'data')

    # 1，加载数据并预处理：将特殊标记替换为 NaN
    colnames = ['ID', 'label', 'RevolvingUtilizationOfUnsecuredLines', 'age', 'NumberOfTime30-59DaysPastDueNotWorse',
                'DebtRatio', 'MonthlyIncome', 'NumberOfOpenCreditLinesAndLoans', 'NumberOfTimes90DaysLate',
                'NumberRealEstateLoansOrLines', 'NumberOfTime60-89DaysPastDueNotWorse', 'NumberOfDependents']

    # 一些文件中使用 98/96 或 'NA' 标记缺失值
    col_nas = ['', 'NA', 'NA', 0, [98, 96], 'NA', 'NA', 'NA', [98, 96], 'NA', [98, 96], 'NA']
    col_na_values = creatDictKV(colnames, col_nas)

    train_path = os.path.join(data_dir, 'cs-training.csv')
    test_path = os.path.join(data_dir, 'cs-test.csv')

    dftrain = pd.read_csv(train_path, na_values=col_na_values)
    # 第一列可能是索引列（Unnamed），如果存在则删除
    if 'Unnamed: 0' in dftrain.columns:
        dftrain = dftrain.drop(columns=['Unnamed: 0'])

    # 保留 ids
    if 'ID' in dftrain.columns:
        train_id = dftrain['ID'].astype(int).tolist()
        dftrain = dftrain.drop(columns=['ID'])
    else:
        train_id = list(range(len(dftrain)))

    # label
    if 'SeriousDlqin2yrs' in dftrain.columns:
        dftrain = dftrain.rename(columns={'SeriousDlqin2yrs': 'label'})

    y = dftrain['label'].astype(int).values
    X = dftrain.drop(columns=['label']).copy()

    # 如果测试集存在 label 列，则读取并保留 id
    dftest = pd.read_csv(test_path, na_values=col_na_values)
    if 'Unnamed: 0' in dftest.columns:
        dftest = dftest.drop(columns=['Unnamed: 0'])
    if 'ID' in dftest.columns:
        test_id = dftest['ID'].astype(int).tolist()
        dftest = dftest.drop(columns=['ID'])
    else:
        test_id = list(range(len(dftest)))
    if 'SeriousDlqin2yrs' in dftest.columns:
        dftest = dftest.rename(columns={'SeriousDlqin2yrs': 'label'})

    X_test = dftest.drop(columns=['label'], errors='ignore').copy()

    # 2，将训练集分层拆分为训练/验证集
    sss = StratifiedShuffleSplit(n_splits=1, test_size=0.33, random_state=0)
    for train_idx, valid_idx in sss.split(X.values, y):
        X_train, X_valid = X.values[train_idx], X.values[valid_idx]
        y_train, y_valid = y[train_idx], y[valid_idx]

    # 3，使用 SimpleImputer 填充缺失值
    imp = SimpleImputer(strategy='mean')
    imp.fit(X_train)
    X_train_imp = imp.transform(X_train)
    X_valid_imp = imp.transform(X_valid)
    X_test_imp = imp.transform(X_test.values)

    # 4，训练模型并调参
    rf = RandomForestClassifier(n_estimators=100,
                                oob_score=True,
                                min_samples_leaf=50,
                                n_jobs=-1,
                                class_weight='balanced_subsample',
                                bootstrap=True,
                                random_state=42)

    # 简单对比基准模型
    lr = LogisticRegression(max_iter=1000)
    lr.fit(X_train_imp, y_train)
    pred_train = lr.predict_proba(X_train_imp)[:, 1]
    computeAUC(y_train, pred_train)
    pred_valid = lr.predict_proba(X_valid_imp)[:, 1]
    computeAUC(y_valid, pred_valid)

    dt = tree.DecisionTreeClassifier(random_state=42)
    dt.fit(X_train_imp, y_train)
    pred_dt = dt.predict_proba(X_valid_imp)[:, 1]
    computeAUC(y_valid, pred_dt)

    xgb = XGBClassifier(
        n_estimators=250,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.0,
        reg_lambda=1.0,
        min_child_weight=1,
        objective='binary:logistic',
        eval_metric='auc',
        tree_method='hist',
        random_state=42,
        n_jobs=-1
    )
    xgb.fit(X_train_imp, y_train)
    pred_xgb_valid = xgb.predict_proba(X_valid_imp)[:, 1]
    computeAUC(y_valid, pred_xgb_valid)

    # Grid search for RF
    param_grid = {"max_features": [2, 3, 4], "min_samples_leaf": [50]}
    grid_search = GridSearchCV(rf, cv=5, scoring='roc_auc', param_grid=param_grid)
    grid_search.fit(X_train_imp, y_train)
    print("the best parameter:", grid_search.best_params_)
    print("the best score:", grid_search.best_score_)

    # 验证
    best = grid_search.best_estimator_
    pred_valid_best = best.predict_proba(X_valid_imp)[:, 1]
    computeAUC(y_valid, pred_valid_best)

    # 将 imputer 和 两个模型分别打包保存，供后端按算法切换
    rf_pipeline = build_pipeline(imp, best)
    xgb_pipeline = build_pipeline(imp, xgb)
    save_path = os.path.join(base_dir, save_model_path)
    bundle = {
        'rf': rf_pipeline,
        'xgb': xgb_pipeline,
        'default': 'rf'
    }
    joblib.dump(bundle, save_path)
    joblib.dump(rf_pipeline, os.path.join(base_dir, 'rf_model.pkl'))
    joblib.dump(xgb_pipeline, os.path.join(base_dir, 'xgb_model.pkl'))
    print(f"Saved trained model bundle to: {save_path}")

    # 如果存在测试集，输出预测概率到 csv
    try:
        pred_test = rf_pipeline.predict_proba(X_test.values)[:, 1]
        pred_test_str = ["%.9f" % x for x in pred_test]
        submission = pd.DataFrame({'Id': test_id, 'Probability': pred_test_str})
        submission_path = os.path.join(base_dir, 'rf_benchmark.csv')
        submission.to_csv(submission_path, index=False)
        print(f"Wrote predictions to: {submission_path}")
        pred_test_xgb = xgb_pipeline.predict_proba(X_test.values)[:, 1]
        pred_test_xgb_str = ["%.9f" % x for x in pred_test_xgb]
        submission_xgb = pd.DataFrame({'Id': test_id, 'Probability': pred_test_xgb_str})
        submission_xgb_path = os.path.join(base_dir, 'xgb_benchmark.csv')
        submission_xgb.to_csv(submission_xgb_path, index=False)
        print(f"Wrote XGBoost predictions to: {submission_xgb_path}")
    except Exception:
        pass


if __name__ == "__main__":
    main()
    
    
    
    
    
    

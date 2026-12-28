def model_for(i):
    from sklearn.preprocessing import StandardScaler, Normalizer
    from sklearn.svm import SVR,SVC
    from sklearn.impute import SimpleImputer
    from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingClassifier, BaggingClassifier
    from sklearn.neural_network import MLPClassifier
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import make_pipeline as pipe
    if i==3672:
        return pipe(StandardScaler(),SVC(kernel='rbf',C=16,gamma=.065,probability=True,random_state=810))
    if i==3711:
        network=MLPClassifier(hidden_layer_sizes=(96,48),activation='tanh',alpha=.02,learning_rate_init=.003,max_iter=90,early_stopping=True,n_iter_no_change=12,validation_fraction=.12,random_state=103)
        return pipe(StandardScaler(),BaggingClassifier(estimator=network,n_estimators=9,max_samples=1.,bootstrap=False,n_jobs=1,random_state=810))
    if i in (3843,3858):
        return pipe(Normalizer(norm='l2'),SVC(kernel='poly',degree=4,coef0=.3,C=12.,gamma=1.,probability=True,random_state=810))
    if i in (3708,361110,361111,361114,3588):
        kw=dict(learning_rate=.075,max_iter=260,l2_regularization=.2,max_leaf_nodes=25,min_samples_leaf=10,early_stopping=False,categorical_features=None,random_state=810)
        if i==3588:kw.update(max_iter=550,l2_regularization=.5,max_leaf_nodes=48,min_samples_leaf=7,learning_rate=.055)
        m=HistGradientBoostingClassifier(**kw)
        if i==361111:return pipe(ColumnTransformer([('without_ids','drop',['lineNo','assgNo'])],remainder='passthrough'),m)
        return m
    if i==2313:return pipe(StandardScaler(),SVR(C=11.,gamma=.10,epsilon=.22))
    if i in (4872,4999):
        return pipe(SimpleImputer(strategy='median'),ExtraTreesRegressor(n_estimators=400,max_features=.85,random_state=810,n_jobs=1,min_samples_leaf=2))
    if i in (2288,2292,2311):return ExtraTreesRegressor(n_estimators=144,max_features=.9,random_state=810,n_jobs=1)
    raise KeyError(i)

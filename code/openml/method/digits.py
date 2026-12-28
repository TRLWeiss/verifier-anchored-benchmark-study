from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import StackingClassifier
from sklearn.preprocessing import Normalizer
from sklearn.svm import SVC
def create():
 base=SVC(kernel='poly',degree=4,coef0=.3,C=12.,gamma=1.,probability=False,random_state=810)
 calibration=LogisticRegression(fit_intercept=False,random_state=810,solver='liblinear')
 a=StackingClassifier(estimators=[('margin',base)],final_estimator=calibration,cv=5,n_jobs=1,stack_method='decision_function')
 return make_pipeline(Normalizer(norm='l2'),a)

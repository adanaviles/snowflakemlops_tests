"""ML Job que ejecuta solo feature engineering en un compute pool con @remote."""

from snowflake.snowpark import Session
from snowflake.ml.jobs import remote
from snowflake.snowpark import Session
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split



COMPUTE_POOL = ""
STAGE_NAME = ""
RUNTIME_ENVIRONMENT = ""

DATABASE = ""
SCHEMA = ""
ROLE = ""
WAREHOUSE = ""

def feature_engineering(session: Session) -> None:
    """Prepara y escribe las tablas de features para entrenamiento."""
    session.use_database(database=DATABASE)
    session.use_schema(schema=SCHEMA)
    session.use_role(role=ROLE)
    session.use_warehouse(warehouse=WAREHOUSE)
    session.custom_package_usage_config = {"enabled": True}
    session.add_packages("scikit-learn")

    df_sp = session.table("IRIS_DATA")

    df_pd = df_sp.select(
        "SEPAL_LENGTH",
        "SEPAL_WIDTH",
        "PETAL_LENGTH",
        "PETAL_WIDTH",
        "SPECIES"
    ).to_pandas()

    x = df_pd[[
        "SEPAL_LENGTH",
        "SEPAL_WIDTH",
        "PETAL_LENGTH",
        "PETAL_WIDTH"
    ]]

    y = df_pd["SPECIES"]


    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        x,
        y_encoded,
        test_size=100,
        random_state=42,
        stratify=y_encoded
    )

    session.write_pandas(
        df=X_train,
        table_name="IRIS_DATA_X_TRAINING_PIPE",
        auto_create_table=True,
        overwrite=True
    )

    y_training_df = session.create_dataframe(
        y_train.tolist(),
        schema=["SPECIES"]
    )
    y_training_df.write.mode("overwrite").save_as_table("IRIS_DATA_Y_TRAINING_PIPE")


def fe_at_pool() -> None:
    """Configura la sesión y lanza el ML job de feature engineering en el compute pool."""
    session = Session.builder.getOrCreate()

    session.use_database(database=DATABASE)
    session.use_schema(schema=SCHEMA)
    session.use_role(role=ROLE)
    session.use_warehouse(warehouse=WAREHOUSE)
    
    @remote(
        compute_pool=COMPUTE_POOL,
        stage_name=STAGE_NAME,
        session=session,
        runtime_environment=RUNTIME_ENVIRONMENT,
    )
    def mljob_fe(session: Session) -> None:
        """Feature engineering en el compute pool."""
        print("ejecuta")
        feature_engineering(session)

    mljob_fe(session=session)

fe_at_pool()